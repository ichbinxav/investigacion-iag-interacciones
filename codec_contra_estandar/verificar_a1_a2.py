"""A1: verificacion del codec en b=2..5 contra el decodificador independiente.
A2: eleccion pre-especificada de la geometria de los k-quants por error de Frobenius.
Uso: python -I verificar_a1_a2.py <dir_modelo> <dir_lib> <salida.json>
"""
import json
import sys
import time

import numpy as np

MODELO, LIB, SALIDA = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, LIB)
import cuant  # noqa: E402
import wl_ref as WL  # noqa: E402

from safetensors import safe_open
import torch  # noqa: E402

out = {}

with safe_open(MODELO + "/model.safetensors", framework="pt") as f:
    claves = list(f.keys())
    clave = [k for k in claves if "embed_tokens" in k]
    assert len(clave) == 1, clave
    Wt = f.get_tensor(clave[0])
out["tensor"] = {"clave": clave[0], "forma": list(Wt.shape), "dtype": str(Wt.dtype),
                 "hay_lm_head": any("lm_head" in k for k in claves),
                 "n_tensores": len(claves)}
W = Wt.to(torch.float32).numpy(); del Wt
n = W.size
out["tensor"]["parametros"] = int(n)
print("tensor", out["tensor"], flush=True)

# ------------------------------------------------------------------ A1
a1 = {}
x = np.ascontiguousarray(W.ravel()[: 1 << 20])
for b in (2, 3, 4, 5):
    t = time.monotonic()
    y, o = cuant.codec_encode(x, b)
    dec = WL.my_decode(o, b)
    d = np.abs(dec.ravel() - y.astype("f8"))
    a1["b%d" % b] = {
        "bytes_por_grupo": int(o.shape[1]),
        "bits_por_peso": o.shape[1] * 8 / 128,
        "max_abs_dif_codificador_vs_decodificador_independiente": float(d.max()),
        "error_relativo_frobenius_en_el_corte": WL.relerr(x, y),
        "segundos_por_Mpeso": (time.monotonic() - t) / (x.size / 1e6),
    }
    print("A1 b=%d" % b, a1["b%d" % b], flush=True)
out["A1_verificacion_codec"] = a1
out["A1_veredicto"] = all(
    v["max_abs_dif_codificador_vs_decodificador_independiente"] == 0.0 for v in a1.values()
)

# ------------------------------------------------------------------ A2
a2 = {}
flat = np.ascontiguousarray(W.ravel())
for nombre in ("q2k", "q2k_fila", "q3k", "q3k_fila", "q4k", "q4k_fila",
               "q5k", "q5k_fila", "q6k", "q6k_fila"):
    t = time.monotonic()
    _, inf = cuant.aplicar(flat, nombre)
    inf["segundos"] = time.monotonic() - t
    a2[nombre] = inf
    print("A2", nombre, "relerr=%.6f" % inf["error_relativo_frobenius"],
          "bpw=%.4f" % inf["bits_por_peso"], "%.0fs" % inf["segundos"], flush=True)
out["A2_geometrias"] = a2
eleccion = {}
for base in ("q2k", "q3k", "q4k", "q5k", "q6k"):
    e_plano = a2[base]["error_relativo_frobenius"]
    e_fila = a2[base + "_fila"]["error_relativo_frobenius"]
    eleccion[base] = {
        "aplanado_256": e_plano, "alineado_fila_224": e_fila,
        "elegido": base if e_plano <= e_fila else base + "_fila",
        "regla": "el que da MENOR error de Frobenius al control (le favorece)",
    }
out["A2_eleccion"] = eleccion
print(json.dumps(eleccion, indent=1), flush=True)

json.dump(out, open(SALIDA, "w"), indent=1, ensure_ascii=False)
print("escrito", SALIDA)
