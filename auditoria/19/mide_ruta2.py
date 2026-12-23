"""Etapa final: original (100, rejilla LVIII) frente a 92 filas/K15/tolerancia 1. Mismo generador, semillas nuevas."""
import sys, time, collections
base = sys.argv[1]; sys.path[:0] = [base, base + '/engine', base + '/engine/previous']
import numpy as np, adaptive as A0
from adaptive import propose, hybrid, fit, route
def nueva(A, y):
    for m, K in ((56, 1), (78, 10), (92, 15)):
        a = fit(A[:m], y[:m], (propose if m == 56 else hybrid)(A[:m], y[:m]), K)
        if a is not None: return m, a
    return 92, None
t0 = time.time(); res = collections.defaultdict(list); ini = int(sys.argv[3])
for seed in range(ini, ini + 100):
    for k in map(int, sys.argv[4:]):
        r = np.random.default_rng(1900000 + 100 * seed + k)
        x = np.zeros(256); j = r.choice(256, k, False); x[j] = r.choice([-1, 1], k) * r.uniform(80, 120, k)
        A = r.integers(2, size=(100, 256)).astype(float); y0 = A @ x + r.uniform(-.999, .999, 100); i = r.choice(100, 4, False)
        for mode in range(5):
            y = y0.copy()
            if mode == 1: y[i] = 2000
            if mode == 2: y[i] += r.uniform(-120, 120, 4)
            if mode == 3: y[i] -= A[i, j[0]] * x[j[0]]
            if mode == 4: y[i] *= -1
            for nom, g in (('original', route), ('nueva', nueva)):
                t = time.perf_counter(); m, s = g(A, y)
                res[k, nom].append((m, s is None, s is not None and s != set(j), 1000 * (time.perf_counter() - t)))
    if time.time() - t0 > float(sys.argv[2]): break
print('semillas', ini, 'a', seed)
for c, v in sorted(res.items()): v = np.array(v); print(c, 'n', len(v), 'lecturas', v[:, 0].mean(), 'abst', int(v[:, 1].sum()), 'err', int(v[:, 2].sum()), 'ms mediana', round(float(np.median(v[:, 3])), 1))
