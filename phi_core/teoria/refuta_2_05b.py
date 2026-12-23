"""05: (a) cuantas piezas distintas guarda el nucleo y por que; (b) busca con UNA casilla mal leida o ruido 10%; rival de barrido sin repetir."""
import sys, os, importlib.util, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__))
def trae(n, f): s = importlib.util.spec_from_file_location(n, os.path.join(AQ, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
N = trae('nuc', '../nucleo.py'); e = trae('e5', '05_enchufe.py'); rg = np.random.default_rng(55)
for sem in range(3):
    q = N.PhiCore([e.Piezas()], semilla=sem); o = []
    for i in range(3):
        A = rg.integers(0, 6, (6, 6)); N.examina(e.Mundo(A), q, 300, 1, 1); a = len(q.mem['piezas'].get('T', [])); q.acaba(); o.append((q.estado, a, len(q.mem['piezas'].get('T', [])), any((T == A).all() for T in q.mem['piezas'].get('T', []))))
    print('semilla', sem, '(estado, antes de acaba, despues, esta la buena)', o, flush=True)
for ru in (0, .05, .1):
    for k in (12, 15, 18, 25):
        S = []; M = []; fuera = 0
        for sem in range(150):
            lib = [rg.integers(0, 6, (6, 6)) for _ in range(3)]; X = rg.permutation(6)[lib[0][rg.permutation(6)][:, rg.permutation(6)]]; p = rg.permutation(36)[:k]; a, b = p // 6, p % 6; v = X[a, b].copy(); z = rg.random(k) < ru; v[z] = rg.integers(0, 6, z.sum())
            s = np.full((6, 6), np.bincount(v).argmax()); V = np.zeros((6, 6, 6))
            for L in lib:
                vis, sol = e.busca(L, a, b, v, k, 100000)
                if sol > 0: V += vis
            fuera += V.sum() == 0; m = np.where(V.sum(2) > 0, V.argmax(2), s); s[a, b] = v; m[a, b] = v; S.append((s == X).mean()); M.append((m == X).mean())
        print('ruido', ru, 'casillas', k, 'barrer', round(np.mean(S), 3), 'con piezas', round(np.mean(M), 3), 'pieza descartada en', fuera, 'de 150', flush=True)
