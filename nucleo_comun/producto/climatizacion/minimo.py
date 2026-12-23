"""POSTERIOR al examen: el 'certificado' de prueba.py lee aunque el cruce ya sea seguro; aquí, el lector exacto del teorema (δ=0)."""
import json
from prueba import *
S = {}
for ed in ED:
    p = ED[ed]; t = []; mal = 0; ref = []; peor = []
    for c in mundo(ed, 60, 3, 2):
        A, G, x = c; u = 1; n = 0; lo = hi = None
        for k in range(len(A)):
            real = 1 if x < L else 0 if x > H else u
            if k: lo = paso(p, lo, u, p['a'][0], 0.); hi = paso(p, hi, u, p['a'][1], p['g'])
            d = lambda v: 1 if v < L else 0 if v > H else u
            if k == 0 or d(lo) != d(hi): n += 1; lo = hi = x
            v = d(lo); mal += v != real; u = v; x = paso(p, x, u, A[k], G[k])
        t.append(n / 3); ref.append(corre(ed, c, None, 0., True)[0])
    S[ed] = dict(minimo_lect_dia=round(float(np.mean(t)), 1), max_zona=round(max(t), 1), prueba_py=round(float(np.mean(ref)), 1), decisiones_distintas=mal)
json.dump(S, open('minimo.json', 'w'), indent=1); print(S)
