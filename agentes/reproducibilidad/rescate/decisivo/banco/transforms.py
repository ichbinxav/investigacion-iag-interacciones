"""Transformaciones de pesos aplicadas en memoria, para pruebas del banco.

Existen por una sola razon: validar de extremo a extremo el intervalo
emparejado y el calculo de potencia hace falta **un segundo modelo**, y el
encargo prohibe descargar nada. Una cuantizacion por redondeo al vecino mas
proximo (RTN) sobre los pesos que ya estan en disco produce ese segundo modelo
sin ocupar ni un byte adicional.

Advertencia que debe acompanar a cualquier cifra obtenida asi, y que es la
misma que ya arrastraba `run_model.py`: esto es una **simulacion
desquantizada**. Los pesos vuelven a BF16 antes de la inferencia. No hay
payload empaquetado, ni cargador, ni prueba de recarga equivalente, y por tanto
**no se puede citar un bits/parametro** para un modelo producido asi: hay que
medirlo con `banco bits` sobre un directorio real.
"""
from __future__ import annotations

from typing import Any, Dict, List

import torch


def _eligible(name: str, p: torch.Tensor, group: int) -> bool:
    return p.ndim == 2 and p.shape[1] % group == 0 and "embed" not in name


def rtn_quantize(
    model, bits: int, group: int = 128, symmetric: bool = False
) -> Dict[str, Any]:
    """Cuantiza y desquantiza in situ por grupos de `group` pesos en la fila.

    Devuelve un informe con los tensores tocados y el error relativo medido,
    que se guarda en el manifiesto de la ejecucion.
    """
    if bits < 2 or bits > 8:
        raise ValueError("bits fuera de rango: %r" % bits)
    tocados: List[Dict[str, Any]] = []
    n_tocados = 0
    n_intactos = 0
    with torch.no_grad():
        for name, p in model.named_parameters():
            if not _eligible(name, p, group):
                n_intactos += p.numel()
                continue
            w = p.detach().to(torch.float32)
            filas, cols = w.shape
            g = w.reshape(filas, cols // group, group)
            if symmetric:
                amax = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8)
                escala = amax / (2 ** (bits - 1) - 1)
                q = torch.clamp(
                    torch.round(g / escala), -(2 ** (bits - 1) - 1), 2 ** (bits - 1) - 1
                )
                deq = q * escala
            else:
                lo = g.amin(dim=-1, keepdim=True)
                hi = g.amax(dim=-1, keepdim=True)
                escala = ((hi - lo) / (2 ** bits - 1)).clamp_min(1e-8)
                q = torch.clamp(torch.round((g - lo) / escala), 0, 2 ** bits - 1)
                deq = q * escala + lo
            err = float(
                (deq - g).pow(2).sum().sqrt() / g.pow(2).sum().sqrt().clamp_min(1e-12)
            )
            p.copy_(deq.reshape(filas, cols).to(p.dtype))
            n_tocados += p.numel()
            tocados.append({"tensor": name, "forma": list(p.shape), "error_relativo_l2": err})
    return {
        "tipo": "rtn",
        "bits": int(bits),
        "grupo": int(group),
        "simetrico": bool(symmetric),
        "tensores_tocados": len(tocados),
        "parametros_tocados": int(n_tocados),
        "parametros_intactos": int(n_intactos),
        "error_relativo_l2_medio": (
            sum(t["error_relativo_l2"] for t in tocados) / len(tocados) if tocados else 0.0
        ),
        "detalle": tocados,
        "advertencia": (
            "simulacion desquantizada en memoria; no hay representacion almacenada, "
            "no se puede derivar bits/parametro de aqui"
        ),
    }


def parse(spec: str) -> Dict[str, Any]:
    """`none`, `rtn4`, `rtn4:64`, `rtn3:128:sym`."""
    if spec in (None, "", "none", "ninguna"):
        return {"tipo": "ninguna"}
    partes = spec.split(":")
    cab = partes[0]
    if not cab.startswith("rtn"):
        raise ValueError("transformacion desconocida: %r" % spec)
    bits = int(cab[3:])
    group = int(partes[1]) if len(partes) > 1 and partes[1] else 128
    sym = len(partes) > 2 and partes[2] in ("sym", "simetrico")
    return {"tipo": "rtn", "bits": bits, "grupo": group, "simetrico": sym}


def apply(model, spec: Dict[str, Any]) -> Dict[str, Any]:
    if spec["tipo"] == "ninguna":
        return {"tipo": "ninguna"}
    if spec["tipo"] == "rtn":
        return rtn_quantize(model, spec["bits"], spec["grupo"], spec["simetrico"])
    raise ValueError(spec)


# ---------------------------------------------------------------------------
# Anadido para el experimento decisivo: cuantizar SOLO el tensor del vocabulario
# (en Qwen2.5-0.5B es a la vez `embed_tokens` y la capa de salida, por atado).
# Se reconstruye en memoria; no se escribe ningun modelo en disco.
# ---------------------------------------------------------------------------
import os as _os
import sys as _sys

_LIB = _os.environ.get("DECISIVO_LIB")


def _cuant():
    if _LIB and _LIB not in _sys.path:
        _sys.path.insert(0, _LIB)
    import cuant
    return cuant


def vocab_quantize(model, brazo: str) -> Dict[str, Any]:
    import numpy as np

    cuant = _cuant()
    emb = model.get_input_embeddings().weight
    out = model.get_output_embeddings().weight
    atado = emb.data_ptr() == out.data_ptr()
    with torch.no_grad():
        w = emb.detach().to(torch.float32).cpu().numpy().ravel().copy()
        rec, inf = cuant.aplicar(w, brazo)
        del w
        emb.copy_(torch.from_numpy(rec).reshape(emb.shape).to(emb.dtype))
        del rec
        # error de Frobenius realmente almacenado (tras el redondeo a bf16)
        w2 = emb.detach().to(torch.float32).cpu().numpy()
    inf.update({
        "tipo": "vocab",
        "tensor": "input_embeddings == output_embeddings" if atado else "input_embeddings",
        "pesos_atados": bool(atado),
        "forma": list(emb.shape),
        "parametros_tocados": int(emb.numel()),
        "parametros_intactos": int(
            sum(p.numel() for p in {id(p): p for p in model.parameters()}.values()) - emb.numel()
        ),
        "dtype_almacenado_tras_copy": str(emb.dtype),
        "advertencia": (
            "simulacion desquantizada en memoria: los pesos vuelven a bfloat16 antes "
            "de la inferencia. Los bytes y bits/peso que se declaran son los del PLAN "
            "de empaquetado del tensor, no los de un archivo en disco. No hay prueba "
            "de recarga equivalente."
        ),
    })
    del w2
    return inf


_parse_base = parse
_apply_base = apply


def parse(spec: str) -> Dict[str, Any]:                       # noqa: F811
    if isinstance(spec, str) and spec.startswith("vocab:"):
        return {"tipo": "vocab", "brazo": spec.split(":", 1)[1]}
    return _parse_base(spec)


def apply(model, spec: Dict[str, Any]) -> Dict[str, Any]:     # noqa: F811
    if spec.get("tipo") == "vocab":
        return vocab_quantize(model, spec["brazo"])
    return _apply_base(model, spec)
