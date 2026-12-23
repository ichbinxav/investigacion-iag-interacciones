"""control: el ruido de refuta_2_nucleo se aplica? y nucleo solo con Piezas, n=20 y 28, ruido 0 y .1, 12 semillas"""
import sys, os, importlib.util, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__))
def trae(n, f): s = importlib.util.spec_from_file_location(n, os.path.join(AQ, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
N = trae('nuc', '../nucleo.py'); e = trae('e5', '05_enchufe.py')
class R(e.Mundo):
    def __init__(s, T, ru, k): s.T, s.ru, s.r, s.n, s.f = T, ru, np.random.default_rng([8, k]), 0, 0
    def limpio(s, u): return (int(s.T[u]),)
    def step(s, u): x = s.limpio(u); y = x if s.r.random() >= s.ru else (int(s.r.integers(6)),); s.n += 1; s.f += x != y; return y
for ru in (0, .1):
    for n in (20, 28):
        a = []; f = t = 0
        for sem in range(12):
            rg = np.random.default_rng([55, sem]); lib = [rg.integers(0, 6, (6, 6)) for _ in range(3)]; X = rg.permutation(6)[lib[rg.integers(3)][rg.permutation(6)][:, rg.permutation(6)]]; l = []
            for mem in (True, False):
                q = N.PhiCore([e.Piezas()], semilla=sem, memoria=mem)
                if mem:
                    for A in lib: N.examina(R(A, 0, sem), q, 300, 1, 1); q.acaba()
                w = R(X, ru, sem); l.append(N.examina(w, q, n, 20, 15)['acierto']); f += w.f; t += w.n
            a.append(l)
        print('ruido', ru, 'n', n, 'con piezas, sin', np.round(np.mean(a, 0), 3), 'fallos reales', round(f / t, 3), flush=True)
