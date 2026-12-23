"""Busca contraejemplos. A: todas las familias de subconjuntos no vacios de 4 puntos, reparto uniforme, y todos los ordenes.
B: reparto al azar en 5 puntos, todos los ordenes. C: transversales perfectos (igualdad del teorema 2) por vuelta atras."""
import numpy as np, itertools as it, time, importlib.util, os
s = importlib.util.spec_from_file_location('foco', os.path.join(os.path.dirname(os.path.abspath(__file__)), '13_foco.py')); F = importlib.util.module_from_spec(s); s.loader.exec_module(F)
def esperas(n):
    "T[orden, subconjunto]"
    S = np.array([[(m >> i) & 1 for i in range(n)] for m in range(1, 2 ** n)], bool); O = np.array(list(it.permutations(range(n)))); return S, np.array([[1 + np.argmax(s[o]) for s in S] for o in O])
def revisa(S, T, W):
    op = (T @ W.T).min(0); C = W @ S; srt = -np.sort(-C, 1); cu = np.concatenate([np.zeros((len(W), 1)), np.cumsum(srt, 1)], 1); lb = np.maximum(0, 1 - cu).sum(1); M = C.max(1); s2 = (1 / M + 1) / 2
    return op, lb, s2
S, T = esperas(4); fam = np.array([[(m >> i) & 1 for i in range(15)] for m in range(1, 2 ** 15)], float); W = fam / fam.sum(1, keepdims=True); op, lb, s2 = revisa(S, T, W)
print('A familias', len(W), 'violan la cota', int((op < lb - 1e-9).sum()), 'violan (1/M+1)/2', int((lb < s2 - 1e-9).sum()), 'igualdad', int((abs(op - lb) < 1e-9).sum()), 'peor optimo/cota', round(float((op / lb).max()), 3))
g = np.array([F.codicioso(S[f > 0], np.full(int(f.sum()), 1 / f.sum()))[1] for f in fam]); print('  codicioso/optimo peor', round(float((g / op).max()), 3), 'iguales', int((abs(g - op) < 1e-6).sum()))
S, T = esperas(5); r = np.random.default_rng(0); W = r.dirichlet(np.full(31, .15), 20000); op, lb, s2 = revisa(S, T, W); print('B repartos', len(W), 'violan', int((op < lb - 1e-9).sum() + (lb < s2 - 1e-9).sum()), 'peor optimo/cota', round(float((op / lb).max()), 3))
def transversal(d, k, r, seg=8):
    "hay k^r puntos que tocan una sola vez cada x_I=a? (sin perder generalidad, incluye el punto 0)"
    P = F.puntos(d, k); I = list(it.combinations(range(d), r)); cel = np.array([[j * k ** r + int(sum(p[i] * k ** e for e, i in enumerate(q))) for j, q in enumerate(I)] for p in P]); t0 = time.process_time(); n = k ** r
    def sigue(libres, m):
        if m == n: return True
        if time.process_time() - t0 > seg: raise TimeoutError
        if not len(libres): return False
        # la casilla de I[0] menos cubierta: hay que cubrirla
        q = cel[libres, 0]; cu = np.bincount(q, minlength=n); us = [c for c in range(n) if c not in usado]
        c = min(us, key=lambda c: cu[c])
        for x in libres[q == c]:
            usado.add(c)
            if sigue(libres[~(cel[libres] == cel[x]).any(1)], m + 1): return True
            usado.discard(c)
        return False
    usado = set()
    usado.add(int(cel[0, 0])); l = np.arange(1, len(P)); l = l[~(cel[l] == cel[0]).any(1)]
    try: return sigue(l, 1)
    except TimeoutError: return 'sin acabar'
print('C  hay transversal perfecto (=> factor 2 exacto):')
for a in ((2, 4, 1), (5, 4, 1), (3, 2, 2), (4, 2, 2), (4, 3, 2), (5, 3, 2), (3, 6, 2), (5, 4, 2), (6, 4, 2)): print('  d,k,r =', a, transversal(*a))
