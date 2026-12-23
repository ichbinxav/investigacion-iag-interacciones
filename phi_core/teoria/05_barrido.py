"""Rival mas fuerte: barrer casillas sin repetir (sin nucleo). Con y sin biblioteca de 3 piezas 6x6x6. Acierto en las 36 casillas y solo en las no vistas."""
import os, importlib.util
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('e', os.path.join(D, '05_enchufe.py')); e = importlib.util.module_from_spec(s); s.loader.exec_module(e)
for n in (10, 12, 14, 17, 20, 28, 40):
    k = min(36, n - -(-n // 13)); R = []
    for sem in range(200):
        rg = np.random.default_rng([56, sem]); lib = [rg.integers(0, 6, (6, 6)) for _ in range(3)]; T = lib[rg.integers(3)]; X = rg.permutation(6)[T[rg.permutation(6)][:, rg.permutation(6)]]; f = []
        for otra in (0, 1):                                            # 1: el universo no sale de la biblioteca
            Y = rg.integers(0, 6, (6, 6)) if otra else X; p = rg.permutation(36)[:k]; a, b = p // 6, p % 6; v = Y[a, b]; S = np.full((6, 6), np.bincount(v).argmax()); V = np.zeros((6, 6, 6)); lleno = 0
            for L in lib:
                vis, sol = e.busca(L, a, b, v, k, 100000)
                if sol > 0: V += vis; lleno += sol
            M = np.where(V.sum(2) > 0, V.argmax(2), S); S[a, b] = v; M[a, b] = v; f += [(S == Y).mean(), (M == Y).mean()]
        R.append(f)
    R = np.array(R); d = R[:, 1] - R[:, 0]; h = R[:, 3] - R[:, 2]
    print(f'n={n} casillas={k} barrer solo {R[:,0].mean():.3f} barrer+piezas {R[:,1].mean():.3f} ganancia {d.mean():+.3f} +- {d.std()/200**.5:.3f} | universo ajeno: solo {R[:,2].mean():.3f} +piezas {R[:,3].mean():.3f} ({h.mean():+.3f} +- {h.std()/200**.5:.3f})', flush=True)
