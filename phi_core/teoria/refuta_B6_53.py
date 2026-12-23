"""Refuta 53: el enchufe real (64 candidatas al azar) contra dos rivales de dos lineas, con zonas cada vez mas raras. 601 = no vista."""
import importlib.util, os, numpy as np
s = importlib.util.spec_from_file_location('e', os.path.join(os.path.dirname(os.path.abspath(__file__)), '53_enchufe.py')); e = importlib.util.module_from_spec(s); s.loader.exec_module(e)
n = 12; X = np.array([[i >> j & 1 for j in range(n)] for i in range(1 << n)]); TOPE = 250
for lit, orden in ((4, 2), (6, 2), (8, 2), (4, 3)):
    r = np.random.default_rng([53, lit, orden]); H = {k: [] for k in ('azar', 'mitad g (64 candidatas)', 'mitad g sin repetir', 'examen (64 candidatas)')}
    for _ in range(30):
        p = r.permutation(n); a = r.integers(0, 2, orden); g = X[:, p[:lit]].all(1).astype(int); roto = (g == 1) & (X[:, p[lit:lit+orden]] == a).all(1)
        for k in H:
            ex = e.Examen(); vis = set(); t = 0
            while t < TOPE:
                t += 1; C = r.integers(0, 1 << n, 64)
                if k == 'azar': u = C[0]
                elif k[0] == 'm':
                    if 'sin' in k: C = [c for c in C if c not in vis] or C
                    q = [c for c in C if g[c] == t % 2]; u = (q or C)[0]; vis.add(u)
                else:
                    u = ex.pregunta([int(c) for c in C], lambda c: tuple(X[c]), lambda c: int(g[c])); u = C[0] if u is None else u; ex.apunta(u, lambda c: tuple(X[c]), int(g[u]))
                if roto[u]: break
            else: t = TOPE+1
            H[k].append(t)
    print(f'zona 1/{2**lit}, orden {orden}:', '; '.join(f'{k} {np.median(v):.0f} / p75 {np.percentile(v,75):.0f} / peor {max(v)}' for k, v in H.items()), flush=True)
