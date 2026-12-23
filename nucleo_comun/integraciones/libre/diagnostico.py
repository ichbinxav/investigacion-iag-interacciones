"""Posterior al examen, no cambia el veredicto: R8 calibrado con las mismas condiciones que el núcleo (los mismos 405 casos y delta 0.05/3)."""
import json, random, os, numpy as np, examen as E
A, N, X, y = E.A, E.N, E.X, E.y; L = {k: [] for k in ('900 casos, 0.05', '900 casos, 0.05/3', '405 casos, 0.05', '405 casos, 0.05/3')}
def ajusta(cam, v, delta):
    b = np.inf, cam[0][:, -1].mean()
    for u in np.unique(np.quantile(v, np.linspace(0, 1, 60)))[::-1]:
        g, f = E.para(cam, v, u)
        if N.cota(int(f.sum()), len(f), delta) > E.RIESGO: break
        if g.mean() < b[1]: b = u, g.mean()
    return b[0]
for s in range(20):
    p = np.random.default_rng(s).permutation(len(X)); mod, pol, ex = p[:500], p[500:1400].tolist(), p[1400:]
    mo = A.Modelo(X[mod], y[mod]); ad = A.Digitos(mo, X, list(range(A.Z))); q = list(pol); random.Random(s).shuffle(q)
    Ce = E.camino(ad, ex, 'todos'); C9, C4 = E.camino(ad, pol, 'todos'), E.camino(ad, q[495:], 'todos')
    for k, C, d in zip(L, (C9, C9, C4, C4), (.05, .05 / 3, .05, .05 / 3)):
        g, f = E.para(Ce, Ce[4], ajusta(C, C[4], d)); L[k].append((g.mean(), f.mean()))
R = {k: dict(coste=float(np.mean([a for a, _ in v])), fallos=float(np.mean([b for _, b in v]))) for k, v in L.items()}
print(json.dumps(R, indent=1)); json.dump(R, open(os.path.join(E.AQUI, 'diagnostico.json'), 'w'), indent=1)
