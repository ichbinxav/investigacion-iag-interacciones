"""Comprobación exacta de la cota: enumera TODOS los repartos de errores en tandas pequeñas y calcula la probabilidad de que la cota falle."""
import sys, os, itertools, numpy as np
from math import comb
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from revision import cota_errores
def hip(M, E, a, s):   # errores detectados: hipergeométrica y detección con probabilidad s
    v = np.zeros(a + 1)
    for x in range(max(0, a - (M - E)), min(a, E) + 1):
        px = comb(E, x) * comb(M - E, a - x) / comb(M, a)
        for y in range(x + 1): v[y] += px * comb(x, y) * s**y * (1 - s)**(x - y)
    return v
tot = 0; peor = {}
for T in ([(12, 6)], [(12, 4), (12, 4)], [(12, 3), (8, 6)], [(10, 5), (14, 2), (6, 3)], [(20, 10), (20, 10)], [(30, 5), (9, 8)], [(8, 4)] * 4):
    n = sum(a for _, a in T); M = sum(m for m, _ in T)
    for al in (.05, .04):
        for s in (1.0, .9, .6):
            U = np.array([cota_errores(k, T, al, s) + k for k in range(n + 1)]); assert all(np.diff(U - np.arange(n + 1)) >= 0) or U.max() >= M, T
            mx = 0
            for E in itertools.product(*[range(m + 1) for m, _ in T]):
                d = np.ones(1)
                for (m, a), e in zip(T, E): d = np.convolve(d, hip(m, e, a, s))
                fallo = d[(np.arange(n + 1) + (U - np.arange(n + 1))) < sum(E)].sum(); mx = max(mx, fallo / al); tot += 1; assert fallo <= al + 1e-12, (T, al, s, E, fallo)
            peor[str(T), al, s] = mx
print(tot, 'configuraciones exactas; ninguna supera el riesgo declarado. Peor fallo / riesgo declarado:', round(max(peor.values()), 3))
for k, v in peor.items(): print(k, round(v, 3))
