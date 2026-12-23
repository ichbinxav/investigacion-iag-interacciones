"""Analisis final: tabla principal, curvas tasa-perplejidad, DiD de H3 y
comparacion de ordenes (Frobenius vs perplejidad).

Uso: python -I analiza.py <dir_decisivo> <M_contrastes> <salida.json>
"""
import json
import math
import os
import sys

import numpy as np

RAIZ, M, SALIDA = sys.argv[1], int(sys.argv[2]), sys.argv[3]
sys.path.insert(0, RAIZ)
from banco import stats as st                                  # noqa: E402

IDX_UNO = 3            # escala de logit 1.00 en la rejilla del banco
ALFA = 0.05

# nombre de ejecucion -> (etiqueta, familia, b nominal, bytes, bits/peso)
N = 151936 * 896


def _bytes(nombre):
    pass


ARMAS = {}


def arma(run, etiqueta, familia, b, bytes_tensor):
    ARMAS[run] = {"etiqueta": etiqueta, "familia": familia, "b": b,
                  "bytes": bytes_tensor, "bits": bytes_tensor * 8 / N}


for b in (2, 3, 4, 5):
    arma("codec%d" % b, "códec b=%d" % b, "codec", b, (N // 128) * (16 * b + 2))
    arma("kqeq%d" % b, "k-quant bytes idénticos b=%d" % b, "kqeq", b, (N // 512) * (64 * b + 8))
for nom, bb, lab, b in (("q2k", 84, "Q2_K", 2), ("q3k", 110, "Q3_K", 3), ("q4k", 144, "Q4_K", 4),
                        ("q5k", 176, "Q5_K", 5), ("q6k", 210, "Q6_K", 6)):
    arma(nom, lab, "kquant_real", b, (N // 256) * bb)
arma("int4g128", "int4 g128 (geometría GPTQ)", "gptq", 4, N * 4 // 8 + (N // 128) * 2 + (N // 128) // 2)

CONTRASTES = [
    # (nombre, control, candidato, para_que)
    ("codec5_vs_control", "control_r1", "codec5", "degradacion"),
    ("q5k_vs_control", "control_r1", "q5k", "degradacion"),
    ("q6k_vs_control", "control_r1", "q6k", "degradacion"),
    ("int4g128_vs_control", "control_r1", "int4g128", "degradacion"),
    ("codec4_vs_control", "control_r1", "codec4", "degradacion"),
    ("q4k_vs_control", "control_r1", "q4k", "degradacion"),
    ("codec3_vs_control", "control_r1", "codec3", "degradacion"),
    ("q3k_vs_control", "control_r1", "q3k", "degradacion"),
    ("codec2_vs_control", "control_r1", "codec2", "degradacion"),
    ("q2k_vs_control", "control_r1", "q2k", "degradacion"),
    ("kqeq5_vs_control", "control_r1", "kqeq5", "degradacion"),
    ("kqeq4_vs_control", "control_r1", "kqeq4", "degradacion"),
    ("kqeq3_vs_control", "control_r1", "kqeq3", "degradacion"),
    ("kqeq2_vs_control", "control_r1", "kqeq2", "degradacion"),
    ("H1_codec5_vs_kqeq5", "codec5", "kqeq5", "cara_a_cara"),
    ("H1b_codec5_vs_q5k", "codec5", "q5k", "cara_a_cara"),
    ("H2_codec4_vs_kqeq4", "codec4", "kqeq4", "cara_a_cara"),
    ("H2b_codec4_vs_q4k", "codec4", "q4k", "cara_a_cara"),
    ("H2c_codec4_vs_int4g128", "codec4", "int4g128", "cara_a_cara"),
    ("H3_codec3_vs_kqeq3", "codec3", "kqeq3", "cara_a_cara"),
    ("H3b_codec3_vs_q3k", "codec3", "q3k", "cara_a_cara"),
    ("codec2_vs_kqeq2", "codec2", "kqeq2", "cara_a_cara"),
    ("codec2_vs_q2k", "codec2", "q2k", "cara_a_cara"),
]
# En los contrastes "cara a cara" el codec va de CONTROL del contraste, de modo
# que un valor NEGATIVO de la diferencia emparejada significa que el k-quant es
# mejor y un valor POSITIVO que el codec es mejor (margen m = log PPL(kq) - log PPL(codec)).


def carga(run):
    d = os.path.join(RAIZ, "ejecuciones", run)
    res = json.load(open(os.path.join(d, "resultado.json")))
    nll = np.load(os.path.join(d, "nll_por_ventana.npy"))[:, IDX_UNO]
    acc = np.load(os.path.join(d, "aciertos_por_ventana.npy")).astype(float)
    return res, nll, acc


runs = {}
for r in list(ARMAS) + ["control_r1", "control_r2"]:
    runs[r] = carga(r)

# ---- determinismo
d_det = runs["control_r2"][1] - runs["control_r1"][1]
determinismo = {
    "max_abs_dif_nll_por_ventana": float(np.abs(d_det).max()),
    "ppl_r1": runs["control_r1"][0]["ppl_t1"],
    "ppl_r2": runs["control_r2"][0]["ppl_t1"],
    "identicas": bool(np.all(d_det == 0.0)),
}

# ---- huella de tokens comun
shas = {r: runs[r][0]["config"]["sha256_tokens"] for r in runs}
assert len(set(shas.values())) == 1, shas
n_vent = runs["control_r1"][0]["ventanas"]
toks = runs["control_r1"][0]["tokens_por_ventana"]

alfa_c = ALFA / M


def interv(out):
    """Intervalo bilateral mas conservador de los cuatro metodos."""
    I = out["intervalos"]
    los = [I["t_emparejada"]["log_ratio_ic"][0], I["normal_con_n_efectivo"]["log_ratio_ic"][0],
           I["bootstrap_iid"]["log_ratio_ic"][0], I["bootstrap_bloques"]["log_ratio_ic"][0]]
    his = [I["t_emparejada"]["log_ratio_ic"][1], I["normal_con_n_efectivo"]["log_ratio_ic"][1],
           I["bootstrap_iid"]["log_ratio_ic"][1], I["bootstrap_bloques"]["log_ratio_ic"][1]]
    return min(los), max(his)


tabla = {}
for nombre, ctrl, cand, tipo in CONTRASTES:
    out = st.comparar(runs[ctrl][1], runs[cand][1], umbral_rel=0.02, n_contrastes=M,
                      alfa_familia=ALFA, tokens_por_ventana=toks)
    lo, hi = interv(out)
    m = out["diferencia_emparejada"]["media_log_ratio"]
    reg = {
        "tipo": tipo, "control_del_contraste": ctrl, "candidato_del_contraste": cand,
        "media_log_ratio": m,
        "pct": (math.exp(m) - 1) * 100,
        "ic_log": [lo, hi],
        "ic_pct": [(math.exp(lo) - 1) * 100, (math.exp(hi) - 1) * 100],
        "sd_emparejada": out["diferencia_emparejada"]["sd"],
        "correlacion": out["diferencia_emparejada"]["correlacion_entre_modelos"],
        "factor_reduccion_emparejar": out["diferencia_emparejada"]["factor_de_reduccion_por_emparejar"],
        "semianchura_pct": out["resolucion_alcanzada"]["semianchura_ic_pct"],
        "n_para_resolver_1pct": st.potencia(
            out["diferencia_emparejada"]["sd"], 0.01, alfa_c, 0.80, 0.0)["n_necesario"],
        "excluye_cero": bool(lo > 0 or hi < 0),
        "signo": "candidato peor" if m > 0 else ("candidato mejor" if m < 0 else "igual"),
    }
    if tipo == "degradacion":
        reg["cruza_umbral_2pct_tras_bonferroni"] = bool(hi >= math.log(1.02))
        reg["cumple_umbral_2pct"] = bool(hi < math.log(1.02))
    else:
        # m = log PPL(kq) - log PPL(codec): positivo = gana el codec
        reg["margen_a_favor_del_codec_pct"] = (math.exp(m) - 1) * 100
        reg["ic_margen_pct"] = reg["ic_pct"]
        reg["veredicto"] = ("gana el códec" if lo > 0 else
                            "gana el k-quant" if hi < 0 else "no resuelto")
    tabla[nombre] = reg

# ---- tabla principal por brazo
principal = {}
for r, meta in ARMAS.items():
    res, nll, acc = runs[r]
    c = tabla[{"codec5": "codec5_vs_control", "codec4": "codec4_vs_control",
               "codec3": "codec3_vs_control", "codec2": "codec2_vs_control",
               "kqeq5": "kqeq5_vs_control", "kqeq4": "kqeq4_vs_control",
               "kqeq3": "kqeq3_vs_control", "kqeq2": "kqeq2_vs_control",
               "q2k": "q2k_vs_control", "q3k": "q3k_vs_control", "q4k": "q4k_vs_control",
               "q5k": "q5k_vs_control", "q6k": "q6k_vs_control",
               "int4g128": "int4g128_vs_control"}[r]]
    tr = res["transformacion_aplicada"]
    principal[r] = {
        **meta,
        "ppl": res["ppl_t1"], "nll": res["nll_t1"],
        "acierto_top1": res["acierto_top1"],
        "bytes_declarados_por_el_cuantizador": tr.get("bytes_tensor"),
        "bits_declarados_por_el_cuantizador": tr.get("bits_por_peso"),
        "error_relativo_frobenius": tr.get("error_relativo_frobenius"),
        "degradacion_pct": c["pct"],
        "ic_degradacion_pct": c["ic_pct"],
        "cruza_umbral_2pct_tras_bonferroni": c["cruza_umbral_2pct_tras_bonferroni"],
    }
    assert abs(principal[r]["bytes_declarados_por_el_cuantizador"] - meta["bytes"]) < 1, r

principal["control"] = {
    "etiqueta": "control bf16 sin cuantizar", "familia": "control", "b": None,
    "bytes": N * 2, "bits": 16.0, "ppl": runs["control_r1"][0]["ppl_t1"],
    "nll": runs["control_r1"][0]["nll_t1"],
    "acierto_top1": runs["control_r1"][0]["acierto_top1"],
    "error_relativo_frobenius": 0.0, "degradacion_pct": 0.0,
}

# ---- H3: diferencia de diferencias
did = {}
for lo_b, hi_b in ((3, 5), (2, 5), (2, 4), (3, 4)):
    d_lo = runs["kqeq%d" % lo_b][1] - runs["codec%d" % lo_b][1]
    d_hi = runs["kqeq%d" % hi_b][1] - runs["codec%d" % hi_b][1]
    D = d_lo - d_hi
    bl = max(1, int(round(len(D) ** (1.0 / 3.0))))
    bi = st.bootstrap_emparejado(D, alfa_c, 20000, 22, 1)
    bb = st.bootstrap_emparejado(D, alfa_c, 20000, 23, bl)
    sd = float(D.std(ddof=1))
    se = sd / math.sqrt(len(D))
    tc = st._t(1 - alfa_c / 2, len(D) - 1)
    lo = min(float(D.mean()) - tc * se, bi["log_ratio_ic"][0], bb["log_ratio_ic"][0])
    hi = max(float(D.mean()) + tc * se, bi["log_ratio_ic"][1], bb["log_ratio_ic"][1])
    did["margen_b%d_menos_margen_b%d" % (lo_b, hi_b)] = {
        "definicion": ("[log PPL(kq-eq b%d) - log PPL(codec b%d)] - "
                       "[log PPL(kq-eq b%d) - log PPL(codec b%d)], emparejado por ventana"
                       % (lo_b, lo_b, hi_b, hi_b)),
        "margen_b%d_pct" % lo_b: (math.exp(float(d_lo.mean())) - 1) * 100,
        "margen_b%d_pct" % hi_b: (math.exp(float(d_hi.mean())) - 1) * 100,
        "did_log": float(D.mean()),
        "ic_did_log": [lo, hi],
        "crece_al_bajar_la_tasa": bool(lo > 0),
        "se_encoge_al_bajar_la_tasa": bool(hi < 0),
        "no_resuelto": bool(lo <= 0 <= hi),
    }

# ---- curvas tasa-perplejidad y equivalencia en bits
def curva(familia):
    pts = sorted([(v["bits"], math.log(v["ppl"]), r)
                  for r, v in principal.items() if v.get("familia") == familia])
    return pts


def equivale(bits_x, logppl_x, pts):
    """Tasa de la familia de `pts` que da la misma log-perplejidad que (bits_x, logppl_x).
    Interpolacion lineal en (bits, log PPL); extrapolacion lineal con los dos
    extremos si cae fuera del rango."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if logppl_x <= min(ys):
        i, j = len(xs) - 2, len(xs) - 1
    elif logppl_x >= max(ys):
        i, j = 0, 1
    else:
        i = max(k for k in range(len(ys) - 1) if min(ys[k], ys[k + 1]) <= logppl_x <= max(ys[k], ys[k + 1]))
        j = i + 1
    if ys[j] == ys[i]:
        return None
    t = (logppl_x - ys[i]) / (ys[j] - ys[i])
    bx = xs[i] + t * (xs[j] - xs[i])
    return {"bits_equivalentes": bx, "ahorro_bits": bx - bits_x,
            "extrapolado": not (min(ys) <= logppl_x <= max(ys)),
            "tramo": [pts[i][2], pts[j][2]]}


curvas = {f: [{"brazo": r, "bits": b, "log_ppl": lp, "ppl": math.exp(lp)}
              for b, lp, r in curva(f)]
          for f in ("codec", "kqeq", "kquant_real")}
equivalencias = {}
for r, v in principal.items():
    if v.get("familia") != "codec":
        continue
    equivalencias[r] = {
        "bits_codec": v["bits"], "ppl": v["ppl"],
        "frente_a_kqeq": equivale(v["bits"], math.log(v["ppl"]), curva("kqeq")),
        "frente_a_kquant_real": equivale(v["bits"], math.log(v["ppl"]), curva("kquant_real")),
    }

# ---- pendientes
pend = {}
for f in ("codec", "kqeq", "kquant_real"):
    pts = curva(f)
    x = np.array([p[0] for p in pts]); y = np.array([p[1] for p in pts])
    A = np.vstack([x, np.ones_like(x)]).T
    sol, *_ = np.linalg.lstsq(A, y, rcond=None)
    pend[f] = {"pendiente_logppl_por_bit": float(sol[0]), "ordenada": float(sol[1]),
               "puntos": [[float(a), float(b)] for a, b in zip(x, y)]}

# ---- orden Frobenius vs orden perplejidad
cmp_orden = {}
items = [(r, v["error_relativo_frobenius"], v["ppl"]) for r, v in principal.items()
         if v.get("familia") in ("codec", "kqeq", "kquant_real", "gptq")]
fr = np.array([i[1] for i in items]); pp = np.array([i[2] for i in items])


def _rank(a):
    o = np.argsort(np.argsort(a))
    return o.astype(float)


rf, rp = _rank(fr), _rank(pp)
rho = float(np.corrcoef(rf, rp)[0, 1])
inversiones = []
for i in range(len(items)):
    for j in range(i + 1, len(items)):
        if (fr[i] - fr[j]) * (pp[i] - pp[j]) < 0:
            inversiones.append({
                "a": items[i][0], "b": items[j][0],
                "frobenius": [fr[i], fr[j]], "ppl": [pp[i], pp[j]],
                "lectura": "%s tiene MENOR error de pesos pero MAYOR perplejidad que %s"
                           % (items[i][0], items[j][0]) if fr[i] < fr[j] else
                           "%s tiene MENOR error de pesos pero MAYOR perplejidad que %s"
                           % (items[j][0], items[i][0]),
            })
cmp_orden = {
    "spearman_frobenius_vs_ppl": rho,
    "n_brazos": len(items),
    "n_pares": len(items) * (len(items) - 1) // 2,
    "n_inversiones": len(inversiones),
    "inversiones": inversiones,
    "nota": ("una correlacion de rangos alta y sin inversiones relevantes significa que el "
             "orden en reconstruccion de pesos predice el orden en perplejidad en este "
             "conjunto de brazos; las inversiones son el hallazgo interesante"),
}
# mismo analisis restringido a bytes comparables (codec vs kqeq al mismo b)
pares_bytes = []
for b in (2, 3, 4, 5):
    c, k = principal["codec%d" % b], principal["kqeq%d" % b]
    pares_bytes.append({
        "b": b, "bytes": c["bytes"],
        "frobenius_codec": c["error_relativo_frobenius"],
        "frobenius_kqeq": k["error_relativo_frobenius"],
        "gana_en_pesos": "codec" if c["error_relativo_frobenius"] < k["error_relativo_frobenius"] else "kqeq",
        "ppl_codec": c["ppl"], "ppl_kqeq": k["ppl"],
        "gana_en_ppl": "codec" if c["ppl"] < k["ppl"] else "kqeq",
        "coincide": (c["error_relativo_frobenius"] < k["error_relativo_frobenius"]) ==
                    (c["ppl"] < k["ppl"]),
    })
cmp_orden["a_bytes_identicos"] = pares_bytes

salida = {
    "n_ventanas": n_vent, "tokens_por_ventana": toks,
    "predicciones": n_vent * toks,
    "sha256_tokens": list(set(shas.values()))[0],
    "contrastes_bonferroni": M, "alfa_familia": ALFA, "alfa_por_contraste": alfa_c,
    "determinismo_del_control": determinismo,
    "tabla_principal": principal,
    "contrastes": tabla,
    "H3_diferencia_de_diferencias": did,
    "curvas_tasa_perplejidad": curvas,
    "pendientes": pend,
    "equivalencia_en_bits": equivalencias,
    "frobenius_vs_perplejidad": cmp_orden,
}
json.dump(salida, open(SALIDA, "w"), indent=1, ensure_ascii=False, allow_nan=False)
print(json.dumps({"determinismo": determinismo,
                  "H1": tabla["H1_codec5_vs_kqeq5"],
                  "H1b": tabla["H1b_codec5_vs_q5k"],
                  "H3": did["margen_b3_menos_margen_b5"]}, indent=1, ensure_ascii=False))
print("escrito", SALIDA)
