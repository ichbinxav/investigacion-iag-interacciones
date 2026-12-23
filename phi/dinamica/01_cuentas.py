"""Aritmetica interna del documento y piezas que quedan determinadas por el enunciado.
No usa ningun parametro inventado salvo donde se dice."""
import json, math, os
import numpy as np
from scipy.stats import beta, fisher_exact, binomtest
AQUI = os.path.dirname(os.path.abspath(__file__))
out = {}

# ---- productos evidentes ----
prod = {
 "PHI-36  6000 = 120*50": 120*50 == 6000,
 "PHI-121 300 = 3*100": 3*100 == 300,
 "PHI-127 120 variables = 60*2": 60*2 == 120,
 "PHI-127 30720 = 60*512": 60*512 == 30720,
 "PHI-127 256 a 4 = 2^8 a 2^2": (2**8, 2**2) == (256, 4),
 "PHI-130 280 estados = 40*7": 40*7 == 280,
 "PHI-133 216 = 36*6": 36*6 == 216,
 "PHI-136 12000 = 60*200": 60*200 == 12000,
 "PHI-146 1440 = 30*16*3": 30*16*3 == 1440,
 "PHI-146 96000 = 30*16*200": 30*16*200 == 96000,
 "PHI-150 9000 = 30*300": 30*300 == 9000}
out["productos"] = prod

# ---- intervalos ----
def cp(k, n, a=.05):
    lo = 0. if k == 0 else beta.ppf(a/2, k, n-k+1)
    hi = 1. if k == n else beta.ppf(1-a/2, k+1, n-k)
    return [float(lo), float(hi)]
def sup(k, n, a=.05):               # cota superior unilateral
    return float(beta.ppf(1-a, k+1, n-k)) if k < n else 1.
out["intervalos95"] = {
 "PHI-150 19/30 estructuras": [19/30]+cp(19, 30),
 "PHI-150 30/30 cambios (cota inferior unilateral)": float(.05**(1/30)),
 "PHI-36 120/120 (cota inferior unilateral)": float(.05**(1/120)),
 "PHI-36 40/40 controles: aceptacion falsa como mucho": sup(0, 40),
 "PHI-127 30/30 controles: aceptacion falsa como mucho": sup(0, 30),
 "PHI-139 0/400: alarma falsa por paso como mucho": sup(0, 400),
 "PHI-139 pasos seguidos sin alarma garantizados (1/cota)": 1/sup(0, 400),
 "PHI-139 si la unidad es la prueba entera (n=1)": sup(0, 1),
 "PHI-139 ceros de n necesarios para acreditar 1e-3 / 1e-4 por paso":
     [math.ceil(math.log(.05)/math.log(1-1e-3)), math.ceil(math.log(.05)/math.log(1-1e-4))],
 "PHI-146 0 falsas aristas de 30*(240-48)=5760: tasa como mucho": sup(0, 5760)}
c = sup(0, 400)
out["prob_alguna_alarma_en_400_pasos_si_tasa_es_la_cota"] = 1-(1-c)**400

# ---- comparaciones comunicadas ----
out["PHI-133 14/36 vs 12/36 Fisher p"] = float(fisher_exact([[14, 22], [12, 24]])[1])
out["PHI-133 azar ya acierta (si dimension uniforme 1..3)"] = float(binomtest(14, 36, 1/3).pvalue)
out["PHI-139 409 vs 599: ahorro %"] = 100*(1-409/599)
out["PHI-139 0.349247 vs 0.35: error relativo %"] = 100*abs(.349247-.35)/.35
out["PHI-121 microsegundos por expresion"] = .212/38946*1e6
out["PHI-130 consultas por automata"] = 4994/40

# ---- PHI-124: que alfabeto de respuestas q es compatible con 761 hipotesis, cota 5 y media 4,35 ----
def media_minima(M, q):
    """profundidad media minima de un arbol de decision q-ario con M hojas (uniforme)"""
    d = 0
    while q**d < M: d += 1
    # hojas a profundidad d-1: maximas a tal que a*q + (M-a) <= q^d
    a = min(q**(d-1), (q**d-M)//(q-1))
    return d, (a*(d-1)+(M-a)*d)/M
out["PHI-124 q -> [cota peor caso, media minima]"] = {q: media_minima(761, q) for q in range(2, 12)}
out["PHI-124 medias comunicadas (activo, secuencial)"] = [4.35, 30.20]

# ---- PHI-121: identidad logica y lo que no se distingue en {0,1} ----
B = [(a, b) for a in (0, 1) for b in (0, 1)]
f = {"a-b(2a-1)": lambda a, b: a-b*(2*a-1), "a+b-2ab": lambda a, b: a+b-2*a*b,
     "(a-b)^2": lambda a, b: (a-b)**2, "a^b": lambda a, b: a ^ b}
out["PHI-121 tablas en {0,1}"] = {k: [g(a, b) for a, b in B] for k, g in f.items()}
out["PHI-121 fuera de {0,1}: valor en (2,3)"] = {k: g(2, 3) for k, g in f.items()}

# ---- Campo: punto fijo y estabilidad ----
k = np.linspace(0, np.pi, 17)
out["campo"] = {
 "ganancia uniforme 0.78+2*0.15": .78+.30,
 "punto fijo uniforme no nulo (1.08-1)/0.08": (1.08-1)/.08,
 "multiplicadores en u=1: min,max": [float((.78-.16+.3*np.cos(k)).min()), float((.78-.16+.3*np.cos(k)).max())],
 "multiplicador uniforme en u=0 (inestable si >1)": 1.08}
json.dump(out, open(os.path.join(AQUI, "res_01.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
