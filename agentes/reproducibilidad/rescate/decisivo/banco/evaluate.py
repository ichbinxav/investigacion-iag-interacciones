"""Evaluador: modelo HF + conjunto de ventanas congelado -> metricas.

Garantias:
  * **vocabulario completo**: la perdida se calcula sobre el softmax de todo el
    vocabulario y se puntuan todas las posiciones. No hay filtrado por
    identificador, ni restriccion a un subconjunto de etiquetas;
  * **emparejable**: se guarda la perdida de cada ventana y de cada token, de
    modo que dos ejecuciones cualesquiera se pueden comparar emparejadas;
  * **determinista**: lote de tamano 1, orden fijo, sin muestreo, semillas
    fijadas, agregacion final en float64 sobre CPU para que no dependa del
    orden de reduccion del acelerador;
  * **reanudable**: cada ventana se anade a `parcial.jsonl` en cuanto termina.
    Al reanudar se exige que la huella de la configuracion y la de los tokens
    coincidan; si no, se aborta en vez de mezclar resultados.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import platform
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

from . import transforms, windows as W
from .hashing import code_fingerprint, read_json, sha_file, sha_json, write_json
from .ledger import Ledger

# Rejilla de escalas de logit. Convencion heredada de run_model.py: el logit se
# MULTIPLICA por el valor, de modo que t > 1 afila la distribucion. t = 1.0 es
# el modelo tal cual y siempre esta en la rejilla.
ESCALAS = (0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15)
IDX_UNO = ESCALAS.index(1.00)


def _device(nombre: str) -> "object":
    import torch

    if nombre == "auto":
        if torch.cuda.is_available():
            nombre = "cuda"
        elif torch.backends.mps.is_available():
            nombre = "mps"
        else:
            nombre = "cpu"
    return torch.device(nombre)


def _env_info() -> Dict[str, Any]:
    import torch
    import transformers

    return {
        "python": sys.version.split()[0],
        "ejecutable": sys.executable,
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "numpy": np.__version__,
        "plataforma": platform.platform(),
        "maquina": platform.machine(),
        "mps_disponible": bool(torch.backends.mps.is_available()),
        "cuda_disponible": bool(torch.cuda.is_available()),
    }


def _model_files(model_dir: Path) -> Dict[str, str]:
    return {
        str(p.relative_to(model_dir)): sha_file(p)
        for p in sorted(model_dir.rglob("*"))
        if p.is_file() and p.name != ".DS_Store"
    }


def _seed_all(seed: int) -> None:
    import torch

    os.environ.setdefault("PYTHONHASHSEED", str(seed))
    torch.manual_seed(seed)
    np.random.seed(seed)
    try:
        torch.use_deterministic_algorithms(True, warn_only=True)
    except Exception:
        pass


def evaluate(
    model_dir,
    windows_path,
    out_dir,
    device: str = "auto",
    dtype: str = "bfloat16",
    attn: str = "eager",
    transform: str = "none",
    seed: int = 22,
    limit: int = None,
    ledger_path=None,
    hash_model: bool = True,
) -> Dict[str, Any]:
    import torch
    from transformers import AutoModelForCausalLM

    model_dir = Path(model_dir).resolve()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    ws = W.load(windows_path)              # verifica su propia huella
    spec_transform = transforms.parse(transform)

    # ---- 1. Registro de huellas de particion: aborta si cambiaron los tokens
    if ledger_path is None:
        ledger_path = out_dir.parent / "ledger_particiones.json"
    led = Ledger(ledger_path)
    clave = "%s:n%d:L%d:off%d" % (ws.split, ws.n_windows, ws.length, ws.meta["offset_tokens"])
    estado_ledger = led.check_and_record(
        clave,
        ws.sha256,
        {
            "jsonl_sha256": ws.meta["jsonl_sha256"],
            "tokenizador_sha256": ws.meta["tokenizador_sha256"],
            "archivo": str(Path(windows_path).resolve()),
        },
    )

    # ---- 2. Configuracion de la ejecucion y su huella
    cfg = {
        "modelo": str(model_dir),
        "ventanas": str(Path(windows_path).resolve()),
        "sha256_tokens": ws.sha256,
        "particion": ws.split,
        "n_ventanas": ws.n_windows if limit is None else min(limit, ws.n_windows),
        "longitud": ws.length,
        "dispositivo": str(_device(device)),
        "dtype": dtype,
        "attn_implementation": attn,
        "transformacion": spec_transform,
        "semilla": seed,
        "escalas_logit": list(ESCALAS),
        "codigo": code_fingerprint()["sha256_conjunto"],
    }
    cfg_sha = sha_json(cfg)

    cfg_path = out_dir / "config.json"
    parcial_path = out_dir / "parcial.jsonl"
    if cfg_path.is_file():
        previo = read_json(cfg_path)
        if previo.get("sha256_config") != cfg_sha:
            dif = {
                k: {"previo": previo.get("config", {}).get(k), "actual": v}
                for k, v in cfg.items()
                if previo.get("config", {}).get(k) != v
            }
            raise RuntimeError(
                "ABORTADO: %s ya contiene una ejecucion con otra configuracion.\n"
                "  huella previa: %s\n  huella actual: %s\n"
                "  %s\n"
                "Usa otro directorio de salida o borra el anterior a mano."
                % (
                    out_dir, previo.get("sha256_config"), cfg_sha,
                    ("Diferencias: %r" % dif) if dif else
                    "La configuracion almacenada coincide campo a campo, asi que la "
                    "huella guardada en config.json no corresponde a su propio "
                    "contenido: el archivo ha sido alterado.",
                )
            )
    else:
        write_json(cfg_path, {"sha256_config": cfg_sha, "config": cfg})

    # ---- 3. Reanudacion
    hechos: Dict[int, Dict[str, Any]] = {}
    malformadas = 0
    if parcial_path.is_file():
        with parcial_path.open(encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    r = json.loads(linea)
                except json.JSONDecodeError:
                    # Linea truncada por una interrupcion. Se descarta y esa
                    # ventana se recalcula. No se interrumpe la lectura: tras una
                    # reanudacion anterior la linea truncada puede haber quedado
                    # en medio del archivo, con registros validos detras.
                    malformadas += 1
                    continue
                if r.get("sha256_config") != cfg_sha:
                    raise RuntimeError(
                        "ABORTADO: %s contiene ventanas de otra configuracion." % parcial_path
                    )
                hechos[int(r["ventana"])] = r
        if malformadas:
            # Se reescribe compactado para que la linea rota no sobreviva a esta
            # reanudacion y obligue a recalcular lo mismo una y otra vez.
            tmp = parcial_path.with_suffix(".jsonl.compacto")
            with tmp.open("w", encoding="utf-8") as g:
                for i in sorted(hechos):
                    g.write(json.dumps(hechos[i], ensure_ascii=False) + "\n")
                g.flush()
                os.fsync(g.fileno())
            os.replace(tmp, parcial_path)
            print(
                "  %d linea(s) truncada(s) descartada(s); parcial.jsonl compactado "
                "con %d ventanas validas" % (malformadas, len(hechos)),
                flush=True,
            )

    n_total = cfg["n_ventanas"]
    pendientes = [i for i in range(n_total) if i not in hechos]

    resumen_carga: Dict[str, Any] = {"cargado": False}
    informe_transform: Dict[str, Any] = {"tipo": "ninguna"}
    if pendientes:
        _seed_all(seed)
        torch.set_grad_enabled(False)
        dev = _device(device)
        td = {"bfloat16": torch.bfloat16, "float16": torch.float16, "float32": torch.float32}[dtype]
        t0 = time.monotonic()
        try:
            m = AutoModelForCausalLM.from_pretrained(
                str(model_dir), local_files_only=True, trust_remote_code=False,
                dtype=td, attn_implementation=attn,
            )
        except TypeError:          # transformers < 5
            m = AutoModelForCausalLM.from_pretrained(
                str(model_dir), local_files_only=True, trust_remote_code=False,
                torch_dtype=td, attn_implementation=attn,
            )
        m = m.to(dev).eval()
        m.config.use_cache = False
        informe_transform = transforms.apply(m, spec_transform)
        resumen_carga = {
            "cargado": True,
            "segundos_carga": time.monotonic() - t0,
            "parametros_model_parameters": int(sum(p.numel() for p in m.parameters())),
            "parametros_unicos": int(
                sum(p.numel() for p in {id(p): p for p in m.parameters()}.values())
            ),
            "vocab_logits": int(m.get_output_embeddings().weight.shape[0]),
        }
        if resumen_carga["vocab_logits"] < ws.meta["vocab_size"]:
            raise RuntimeError(
                "el cabezal produce %d logits y el tokenizador declara %d simbolos: "
                "el conjunto de ventanas y el modelo no casan"
                % (resumen_carga["vocab_logits"], ws.meta["vocab_size"])
            )

        escalas = torch.tensor(ESCALAS, dtype=torch.float32, device=dev)
        t_eval = time.monotonic()
        with parcial_path.open("a", encoding="utf-8") as sal:
            for i in pendientes:
                fila = torch.from_numpy(np.ascontiguousarray(ws.tokens[i])).to(dev)
                entrada = fila[None, :-1]
                etiquetas = fila[1:]
                logits = m(entrada, use_cache=False).logits[0].to(torch.float32)
                # Perdida por token, vocabulario completo, una escala cada vez
                # para no multiplicar el pico de memoria por len(ESCALAS).
                por_token = np.empty((ws.length, len(ESCALAS)), dtype=np.float32)
                for j in range(len(ESCALAS)):
                    lp = torch.log_softmax(logits * escalas[j], dim=-1)
                    nll = -lp.gather(1, etiquetas[:, None]).squeeze(1)
                    por_token[:, j] = nll.detach().to("cpu").numpy()
                    del lp, nll
                aciertos = int((logits.argmax(-1) == etiquetas).sum().item())
                del logits
                reg = {
                    "sha256_config": cfg_sha,
                    "ventana": i,
                    "tokens": int(ws.length),
                    "aciertos_top1": aciertos,
                    "nll_media_por_escala": [
                        float(np.mean(por_token[:, j].astype(np.float64)))
                        for j in range(len(ESCALAS))
                    ],
                    "nll_por_token": [
                        [round(float(x), 7) for x in por_token[:, j]] for j in range(len(ESCALAS))
                    ],
                }
                sal.write(json.dumps(reg, ensure_ascii=False) + "\n")
                sal.flush()
                os.fsync(sal.fileno())
                hechos[i] = reg
                if (i + 1) % 16 == 0 or i == pendientes[-1]:
                    print(
                        "  ventana %3d/%d  nll(t=1)=%.6f" % (
                            i + 1, n_total, reg["nll_media_por_escala"][IDX_UNO]),
                        flush=True,
                    )
        resumen_carga["segundos_inferencia"] = time.monotonic() - t_eval
        resumen_carga["ventanas_calculadas_en_esta_ejecucion"] = len(pendientes)
        del m

    # ---- 4. Agregacion determinista en float64
    orden = sorted(hechos)
    if orden != list(range(n_total)):
        raise RuntimeError("faltan ventanas tras la reanudacion: %r" % (set(range(n_total)) - set(orden)))

    nll_win = np.array(
        [hechos[i]["nll_media_por_escala"] for i in orden], dtype=np.float64
    )                                                        # (n, n_escalas)
    por_token = np.array(
        [hechos[i]["nll_por_token"] for i in orden], dtype=np.float32
    ).transpose(0, 2, 1)                                     # (n, L, n_escalas)
    aciertos = np.array([hechos[i]["aciertos_top1"] for i in orden], dtype=np.int64)
    toks = np.array([hechos[i]["tokens"] for i in orden], dtype=np.int64)

    np.save(out_dir / "nll_por_ventana.npy", nll_win)
    np.save(out_dir / "nll_por_token.npy", por_token)
    np.save(out_dir / "aciertos_por_ventana.npy", aciertos)

    media_por_escala = nll_win.mean(axis=0)
    res = {
        "generado": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "sha256_config": cfg_sha,
        "config": cfg,
        "estado_ledger_particion": estado_ledger,
        "ventanas": int(n_total),
        "tokens_por_ventana": int(ws.length),
        "predicciones_puntuadas": int(toks.sum()),
        "vocabulario_completo": True,
        "filtro_vocabulario": "ninguno",
        "escalas_logit": list(ESCALAS),
        "nll_media_por_escala": media_por_escala.tolist(),
        "ppl_por_escala": np.exp(media_por_escala).tolist(),
        "escala_minima_en_esta_particion": float(ESCALAS[int(media_por_escala.argmin())]),
        "nll_t1": float(media_por_escala[IDX_UNO]),
        "ppl_t1": float(np.exp(media_por_escala[IDX_UNO])),
        "acierto_top1": float(aciertos.sum() / toks.sum()),
        "acierto_top1_por_ventana": (aciertos / toks).tolist(),
        "nll_t1_por_ventana": nll_win[:, IDX_UNO].tolist(),
        "desviacion_tipica_nll_ventana_t1": float(nll_win[:, IDX_UNO].std(ddof=1)),
        "error_tipico_nll_ventana_t1": float(
            nll_win[:, IDX_UNO].std(ddof=1) / np.sqrt(n_total)
        ),
        "nll_por_token_media_t1": float(por_token[:, :, IDX_UNO].astype(np.float64).mean()),
        "ventanas_meta": ws.meta,
        "carga": resumen_carga,
        "transformacion_aplicada": informe_transform,
        "arrays": {
            "nll_por_ventana.npy": "(ventanas, escalas) float64, NLL media por ventana",
            "nll_por_token.npy": (
                "(ventanas, tokens, escalas) float32, NLL de cada prediccion. Se "
                "serializa en parcial.jsonl con 7 decimales, lo que son 8 cifras "
                "significativas para un NLL del orden de 3: por encima de la "
                "precision de float32, asi que no hay perdida. La media por ventana "
                "que alimenta la comparacion se guarda aparte a precision completa."
            ),
            "aciertos_por_ventana.npy": "(ventanas,) int64, aciertos top-1 por ventana",
        },
        "advertencias": [
            "el acierto top-1 es invariante a la escala de logit: argmax no cambia",
            "las ventanas proceden de texto concatenado y contiguo; no son "
            "independientes entre si, lo que afecta a cualquier intervalo que las "
            "trate como tales (vease el bootstrap por bloques en `comparar`)",
        ],
    }
    write_json(out_dir / "resultado.json", res)

    manifiesto = {
        "sha256_config": cfg_sha,
        "config": cfg,
        "codigo": code_fingerprint(),
        "datos": {
            "ventanas_archivo": str(Path(windows_path).resolve()),
            "ventanas_sha256_archivo": sha_file(windows_path),
            "sha256_tokens": ws.sha256,
            "sha256_config_ventanas": ws.meta["sha256_config"],
            "jsonl_sha256": ws.meta["jsonl_sha256"],
            "manifest_origen": ws.meta["manifest_origen"],
        },
        "modelo": {
            "directorio": str(model_dir),
            "revision": (
                read_json(model_dir / "revision.json") if (model_dir / "revision.json").is_file() else None
            ),
            "archivos_sha256": _model_files(model_dir) if hash_model else "omitido (--sin-hash-modelo)",
        },
        "entorno": _env_info(),
        "ledger_particiones": str(Path(ledger_path).resolve()),
    }
    manifiesto["sha256_manifiesto"] = sha_json(
        {k: v for k, v in manifiesto.items() if k != "entorno"}
    )
    write_json(out_dir / "manifiesto.json", manifiesto)
    return res
