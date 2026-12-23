import json, numpy as np
from prueba_a import secuencia
A = np.load('aciertos_a.npz')['A']; K, N = A.shape; t = A.sum(1); out = {}
for fr in (.05, .1, .172, .3, .5):
    n = round(fr * N); d = []; dec = []
    for s in range(1000):
        g = np.random.default_rng(s); i = g.permutation(N)[:n]; h = A[:, i].sum(1); d.append(t.max() - t[g.choice(np.flatnonzero(h == h.max()))])
    d = np.array(d); out[f'submuestra_{fr}'] = dict(no_elige_la_mejor=float((d > 0).mean()), perdida_media=float(d.mean()), p95=float(np.quantile(d, .95)), max=int(d.max()))
r = [secuencia(A[np.random.default_rng(s).permutation(K)], 'historia', np.random.default_rng(s)) for s in range(30)]
out['historia_reparto'] = dict(parte_evaluar_lideres=float(np.mean([(K - x[3]) / K for x in r])), parte_rechazos=float(np.mean([x[3] * x[2] / K for x in r])))
o = np.argsort(-t); out['orden_mejor_primero'] = secuencia(A[o], 'historia', np.random.default_rng(0))[0]; out['orden_peor_primero'] = secuencia(A[o[::-1]], 'historia', np.random.default_rng(0))[0]
out['formula'] = []
for ac in (.5, .7, .9, .97):                 # N=1000; el candidato acierta 2 puntos menos y discrepa en 10 % (4 % si 0,97)
    N1 = 1000; R = round(ac * N1); W = N1 - R; G, L = (10, 30) if ac == .97 else (40, 60)
    out['formula'].append(dict(acierto=ac, minimo=W / N1, primero_fallos=(W + G * (R + 1) / (L + 1)) / N1, azar=W * (N1 + 1) / (W - G + L + 1) / N1))
json.dump(out, open('res_a3.json', 'w'), indent=1); print(json.dumps(out, indent=0))
