"""Repite las 600 ejecuciones de LXI/extended.csv (mismas semillas y senales) con la ruta 56/K1, 78/K10, 93/K15 y, si falla, la etapa original de 100.
Riesgo por union < 0,000138 + 0,000584 = 0,000722 (mide_total.py).
Uso: repite_lxi.py CARPETA_LX semilla_desde semilla_hasta salida.csv"""
import sys, csv, numpy as np
base = sys.argv[1]; sys.path[:0] = [base, base + '/engine', base + '/engine/previous']
from adaptive import propose, hybrid, fit, route
def nueva(A, y):
    for m, K in ((56, 1), (78, 10), (93, 15)):
        a = fit(A[:m], y[:m], (propose if m == 56 else hybrid)(A[:m], y[:m]), K)
        if a is not None: return m, a
    return route(A, y)   # las etapas 56/K1 y 78/K9 ya fallaron: solo puede contestar la de 100
out = csv.writer(open(sys.argv[4], 'a'))
for seed in range(int(sys.argv[2]), int(sys.argv[3])):
    for k in range(1, 16):
        r = np.random.default_rng(610000 + 100 * seed + k)
        x = np.zeros(256); j = r.choice(256, k, False); x[j] = r.choice([-1, 1], k) * r.uniform(80, 120, k)
        A = r.integers(2, size=(100, 256)).astype(float); y0 = A @ x + r.uniform(-.999, .999, 100); i = r.choice(100, 4, False)
        for mode in range(5):
            y = y0.copy()
            if mode == 1: y[i] = 2000
            if mode == 2: y[i] += r.uniform(-120, 120, 4)
            if mode == 3: y[i] -= A[i, j[0]] * x[j[0]]
            if mode == 4: y[i] *= -1
            m, a = nueva(A, y); out.writerow([seed, k, mode, m, int(a is None), int(a is not None and a != set(j))])
