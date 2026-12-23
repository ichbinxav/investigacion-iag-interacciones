"""Interfaz de linea de ordenes del banco de pruebas."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from . import bits as bits_mod, evaluate as ev, stats as st, windows as W
from .hashing import code_fingerprint, read_json, sha_file, write_json


def _p(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False), flush=True)


# --------------------------------------------------------------------------- congelar
def cmd_congelar(a) -> None:
    ws = W.freeze(
        a.datos, a.particion, a.tokenizador, a.ventanas, a.longitud, a.salida,
        offset=a.offset,
    )
    _p({
        "archivo": str(Path(a.salida).resolve()),
        "particion": ws.split,
        "ventanas": ws.n_windows,
        "longitud": ws.length,
        "predicciones": ws.n_predictions,
        "sha256_tokens": ws.sha256,
        "sha256_config_ventanas": ws.meta["sha256_config"],
        "tokens_disponibles_en_la_particion": ws.meta["tokens_disponibles"],
        "ventanas_maximas_posibles": ws.meta["tokens_disponibles"] // (ws.length + 1),
    })


# --------------------------------------------------------------------------- evaluar
def cmd_evaluar(a) -> None:
    res = ev.evaluate(
        a.modelo, a.ventanas, a.salida, device=a.dispositivo, dtype=a.dtype,
        attn=a.attn, transform=a.transformacion, seed=a.semilla, limit=a.limite,
        ledger_path=a.ledger, hash_model=not a.sin_hash_modelo,
    )
    _p({k: res[k] for k in (
        "sha256_config", "ventanas", "tokens_por_ventana", "predicciones_puntuadas",
        "ppl_t1", "nll_t1", "acierto_top1", "desviacion_tipica_nll_ventana_t1",
        "error_tipico_nll_ventana_t1", "escala_minima_en_esta_particion",
        "ppl_por_escala", "estado_ledger_particion",
    )})


# --------------------------------------------------------------------------- comparar
def _columna(run_dir: Path, escala: float) -> int:
    res = read_json(run_dir / "resultado.json")
    escalas = res["escalas_logit"]
    for i, e in enumerate(escalas):
        if abs(e - escala) < 1e-12:
            return i
    raise ValueError("escala %r no esta en la rejilla %r de %s" % (escala, escalas, run_dir))


def _escala_dev(dev_dir) -> float:
    res = read_json(Path(dev_dir) / "resultado.json")
    if res["config"]["particion"] != "dev":
        raise RuntimeError(
            "ABORTADO: %s es de la particion '%s'. La escala de logit solo puede "
            "elegirse en desarrollo." % (dev_dir, res["config"]["particion"])
        )
    return float(res["escala_minima_en_esta_particion"])


def cmd_comparar(a) -> None:
    ra, rb = Path(a.control), Path(a.candidato)
    res_a, res_b = read_json(ra / "resultado.json"), read_json(rb / "resultado.json")

    if res_a["config"]["sha256_tokens"] != res_b["config"]["sha256_tokens"]:
        raise SystemExit(
            "ABORTADO: control y candidato se han evaluado sobre tokens distintos.\n"
            "  control  : %s (%s)\n  candidato: %s (%s)\n"
            "La comparacion emparejada por ventana carece de sentido."
            % (res_a["config"]["sha256_tokens"], ra, res_b["config"]["sha256_tokens"], rb)
        )
    if res_a["config"]["particion"] != res_b["config"]["particion"]:
        raise SystemExit("ABORTADO: particiones distintas.")

    if a.dev_control or a.dev_candidato:
        if not (a.dev_control and a.dev_candidato):
            raise SystemExit(
                "ABORTADO: la politica de escala elegida en dev exige --dev-control y "
                "--dev-candidato. Dar uno solo seria tratar distinto al control."
            )
        esc_a, esc_b = _escala_dev(a.dev_control), _escala_dev(a.dev_candidato)
        politica = "elegida en dev, por modelo, identico procedimiento para ambos"
    else:
        esc_a = esc_b = float(a.escala)
        politica = "fija e identica para ambos"

    ia, ib = _columna(ra, esc_a), _columna(rb, esc_b)
    nll_a = np.load(ra / "nll_por_ventana.npy")[:, ia]
    nll_b = np.load(rb / "nll_por_ventana.npy")[:, ib]

    out = st.comparar(
        nll_a, nll_b, umbral_rel=a.umbral, n_contrastes=a.contrastes,
        alfa_familia=a.alfa, potencia_objetivo=a.potencia, bloque=a.bloque,
        n_rep=a.replicas, semilla=a.semilla,
        tokens_por_ventana=res_a["tokens_por_ventana"],
    )
    out["procedencia"] = {
        "control": {
            "directorio": str(ra.resolve()), "modelo": res_a["config"]["modelo"],
            "transformacion": res_a["config"]["transformacion"],
            "escala_logit": esc_a, "sha256_config": res_a["sha256_config"],
        },
        "candidato": {
            "directorio": str(rb.resolve()), "modelo": res_b["config"]["modelo"],
            "transformacion": res_b["config"]["transformacion"],
            "escala_logit": esc_b, "sha256_config": res_b["sha256_config"],
        },
        "particion": res_a["config"]["particion"],
        "sha256_tokens": res_a["config"]["sha256_tokens"],
        "politica_de_escala": politica,
        "trato_simetrico": (
            "el control recibe exactamente el mismo tratamiento que el candidato: "
            "mismas ventanas, misma rejilla de escalas, misma politica de seleccion"
        ),
        "codigo": code_fingerprint()["sha256_conjunto"],
    }
    # Acierto top-1 emparejado, por si interesa como metrica secundaria
    acc_a = np.load(ra / "aciertos_por_ventana.npy").astype(np.float64)
    acc_b = np.load(rb / "aciertos_por_ventana.npy").astype(np.float64)
    toks = res_a["tokens_por_ventana"]
    dacc = (acc_b - acc_a) / toks
    out["acierto_top1"] = {
        "control": float(acc_a.sum() / (len(acc_a) * toks)),
        "candidato": float(acc_b.sum() / (len(acc_b) * toks)),
        "diferencia_media_pp": float(dacc.mean() * 100),
        "error_tipico_pp": float(dacc.std(ddof=1) / np.sqrt(len(dacc)) * 100),
    }
    if a.salida:
        write_json(a.salida, out)
    _p(out)


# --------------------------------------------------------------------------- bits
def cmd_bits(a) -> None:
    out = bits_mod.account(a.modelo, parametros=a.parametros, hash_files=not a.sin_hash)
    if a.salida:
        write_json(a.salida, out)
    resumen = {k: out[k] for k in (
        "directorio", "parametros_denominador", "n_archivos", "bytes_totales",
        "bits_por_parametro", "bytes_por_categoria", "bits_por_parametro_por_categoria",
    )}
    resumen["conteo_parametros"] = out["conteo_parametros"]
    resumen["declaracion"] = out["declaracion"]
    _p(resumen)


# --------------------------------------------------------------------------- potencia
def cmd_potencia(a) -> None:
    if a.desde_comparacion:
        cmp_ = read_json(a.desde_comparacion)
        sigma = cmp_["diferencia_emparejada"]["sd"]
        n = cmp_["n_ventanas"]
    elif a.sigma is not None:
        sigma, n = a.sigma, a.n
    else:
        raise SystemExit("hace falta --sigma o --desde-comparacion")
    alfa = a.alfa / max(1, a.contrastes)
    escenarios = {
        "candidato_identico_al_control": st.potencia(sigma, a.umbral, alfa, a.potencia, 0.0),
    }
    for real in a.degradacion_real:
        escenarios["degradacion_real_%g_pct" % (real * 100)] = st.potencia(
            sigma, a.umbral, alfa, a.potencia, real
        )
    _p({
        "sigma_d": sigma,
        "n_actual": n,
        "umbral_pct": a.umbral * 100,
        "alfa_familia": a.alfa,
        "contrastes": a.contrastes,
        "alfa_por_contraste": alfa,
        "potencia_objetivo": a.potencia,
        "escenarios": escenarios,
    })


# --------------------------------------------------------------------------- verificar
def cmd_verificar(a) -> None:
    d = Path(a.ejecucion)
    man = read_json(d / "manifiesto.json")
    res = read_json(d / "resultado.json")
    problemas = []
    ahora = code_fingerprint()["sha256_conjunto"]
    if man["config"]["codigo"] != ahora:
        problemas.append("el codigo del banco ha cambiado desde la ejecucion")
    wp = Path(man["datos"]["ventanas_archivo"])
    if wp.is_file():
        if sha_file(wp) != man["datos"]["ventanas_sha256_archivo"]:
            problemas.append("el archivo de ventanas ha cambiado")
        else:
            ws = W.load(wp)
            if ws.sha256 != man["datos"]["sha256_tokens"]:
                problemas.append("la huella de tokens no coincide")
    else:
        problemas.append("falta el archivo de ventanas: %s" % wp)
    md = Path(man["modelo"]["directorio"])
    if isinstance(man["modelo"]["archivos_sha256"], dict):
        for rel, h in man["modelo"]["archivos_sha256"].items():
            f = md / rel
            if not f.is_file():
                problemas.append("falta %s" % f)
            elif sha_file(f) != h:
                problemas.append("ha cambiado %s" % f)
    _p({
        "ejecucion": str(d.resolve()),
        "sha256_config": res["sha256_config"],
        "sha256_manifiesto": man["sha256_manifiesto"],
        "ppl_t1": res["ppl_t1"],
        "problemas": problemas,
        "integro": not problemas,
    })
    if problemas:
        sys.exit(1)


# --------------------------------------------------------------------------- parser
def build() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="banco",
        description="Banco de pruebas reproducible para cuantizacion de pesos.",
    )
    sub = p.add_subparsers(dest="orden", required=True)

    c = sub.add_parser("congelar", help="congela un conjunto de ventanas y lo hashea")
    c.add_argument("--datos", required=True)
    c.add_argument("--particion", required=True, choices=list(W.SPLITS))
    c.add_argument("--tokenizador", required=True)
    c.add_argument("--ventanas", type=int, default=128)
    c.add_argument("--longitud", type=int, default=256)
    c.add_argument("--offset", type=int, default=0)
    c.add_argument("--salida", required=True)
    c.set_defaults(func=cmd_congelar)

    e = sub.add_parser("evaluar", help="evalua un modelo sobre un conjunto congelado")
    e.add_argument("--modelo", required=True)
    e.add_argument("--ventanas", required=True)
    e.add_argument("--salida", required=True)
    e.add_argument("--dispositivo", default="auto")
    e.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float16", "float32"])
    e.add_argument("--attn", default="eager")
    e.add_argument("--transformacion", default="none",
                   help="none | rtn4 | rtn4:128 | rtn3:128:sym (simulacion en memoria)")
    e.add_argument("--semilla", type=int, default=22)
    e.add_argument("--limite", type=int, default=None)
    e.add_argument("--ledger", default=None)
    e.add_argument("--sin-hash-modelo", action="store_true")
    e.set_defaults(func=cmd_evaluar)

    k = sub.add_parser("comparar", help="intervalo emparejado por ventana y potencia")
    k.add_argument("--control", required=True)
    k.add_argument("--candidato", required=True)
    k.add_argument("--umbral", type=float, default=0.02)
    k.add_argument("--contrastes", type=int, default=1, help="numero de contrastes para Bonferroni")
    k.add_argument("--alfa", type=float, default=0.05)
    k.add_argument("--potencia", type=float, default=0.80)
    k.add_argument("--bloque", type=int, default=None)
    k.add_argument("--replicas", type=int, default=20000)
    k.add_argument("--semilla", type=int, default=22)
    k.add_argument("--escala", type=float, default=1.0)
    k.add_argument("--dev-control", default=None)
    k.add_argument("--dev-candidato", default=None)
    k.add_argument("--salida", default=None)
    k.set_defaults(func=cmd_comparar)

    b = sub.add_parser("bits", help="bits por parametro de un directorio de modelo")
    b.add_argument("--modelo", required=True)
    b.add_argument("--parametros", type=int, default=None)
    b.add_argument("--sin-hash", action="store_true")
    b.add_argument("--salida", default=None)
    b.set_defaults(func=cmd_bits)

    o = sub.add_parser("potencia", help="ventanas necesarias para resolver un umbral")
    o.add_argument("--desde-comparacion", default=None)
    o.add_argument("--sigma", type=float, default=None)
    o.add_argument("--n", type=int, default=None)
    o.add_argument("--umbral", type=float, default=0.02)
    o.add_argument("--alfa", type=float, default=0.05)
    o.add_argument("--contrastes", type=int, default=1)
    o.add_argument("--potencia", type=float, default=0.80)
    o.add_argument("--degradacion-real", type=float, nargs="*", default=[0.01, 0.015])
    o.set_defaults(func=cmd_potencia)

    v = sub.add_parser("verificar", help="revalida las huellas de una ejecucion")
    v.add_argument("--ejecucion", required=True)
    v.set_defaults(func=cmd_verificar)

    return p


def main(argv=None) -> None:
    a = build().parse_args(argv)
    a.func(a)
