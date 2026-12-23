"""Ruta de LX con techo 9 (original) y 10 (cota nueva). Uso: mide_ruta.py CARPETA_LX seg_max k...
Ejecuta el codigo original extraido del ZIP, sin tocarlo. Semillas nuevas."""
import sys, os, time, contextlib, collections
base = sys.argv[1]
sys.path[:0] = [base, base + '/engine', base + '/engine/previous']
import numpy as np, adaptive as A0
from adaptive import propose, hybrid, fit
def etapas(A, y):
    v = fit(A[:56], y[:56], propose(A[:56], y[:56]), 1)
    if v is not None: return (56, v), (56, v)
    z = hybrid(A[:78], y[:78]); a = fit(A[:78], y[:78], z, 9); b = fit(A[:78], y[:78], z, 10)
    return ((78, a) if a is not None else None), ((78, b) if b is not None else None)
t0 = time.time(); res = collections.defaultdict(list)
for seed in range(12):
    for k in map(int, sys.argv[3:]):
        r = np.random.default_rng(1900000 + 100 * seed + k)
        x = np.zeros(256); j = r.choice(256, k, False); x[j] = r.choice([-1, 1], k) * r.uniform(80, 120, k)
        A = r.integers(2, size=(100, 256)).astype(float); base_y = A @ x + r.uniform(-.999, .999, 100); i = r.choice(100, 4, False)
        for mode in range(5):
            y = base_y.copy()
            if mode == 1: y[i] = 2000
            if mode == 2: y[i] += r.uniform(-120, 120, 4)
            if mode == 3: y[i] -= A[i, j[0]] * x[j[0]]
            if mode == 4: y[i] *= -1
            p, q = etapas(A, y)
            if p is None or q is None:
                c = A0.legacy.verify(A, y)[1]; c = (100, c)
                p = p or c; q = q or c
            for nom, (m, s) in (('K9', p), ('K10', q)): res[k, nom].append((m, s is None, s is not None and s != set(j)))
    if time.time() - t0 > float(sys.argv[2]): break
print('semillas', seed + 1)
for c, v in sorted(res.items()): v = np.array(v); print(c, 'n', len(v), 'lecturas medias', v[:, 0].mean(), 'abstenciones', int(v[:, 1].sum()), 'errores', int(v[:, 2].sum()))
