"""Refutador 4, resultado 16. a: lema y arbol en leyes al azar mayores que las del autor. b: rival evidente (solo casillas que algun dato usa, precio = ln de cuantas son) y casillas cambiadas NO frecuentes."""
import sys, os, math, importlib.util, itertools as it
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('r16', os.path.join(AQ, '16_reparar.py')); R16 = importlib.util.module_from_spec(s); s.loader.exec_module(R16); P, Q = R16.P, R16.Q
if sys.argv[1] == 'a':
    r = np.random.default_rng(416); mal = arb = prof = 0
    def corre(T, x):
        z = x[0]; ras = []
        for i, a in enumerate(x[1:]): ras.append((i, a, z)); z = T[i, a, z]
        return z, ras
    for _ in range(3000):
        p, A, q, k = int(r.integers(1, 5)), int(r.integers(1, 4)), int(r.integers(2, 4)), int(r.integers(1, 4)); L = r.integers(0, q, (p, A, q)); M = L.copy()
        for c in r.permutation(L.size)[:k]: c = np.unravel_index(c, L.shape); M[c] = r.integers(q)
        X = [tuple([int(r.integers(q))] + [int(a) for a in r.integers(0, A, p)]) for _ in range(6)]; dif = int((L != M).sum())
        # bajada del arbol con el lema: siempre debe haber hijo mas cercano, y acabar en <= dif pasos
        N = L.copy(); t = 0
        while True:
            f = [x for x in X if corre(N, x)[0] != corre(M, x)[0]]
            if not f: break
            c = [c for c in corre(N, f[0])[1] if N[c] != M[c]]
            if not c: mal += 1; break
            N[c[0]] = M[c[0]]; t += 1
        prof += t > dif
    print('3000 leyes: lema roto', mal, '| arbol mas hondo que k', prof)
else:
    k, R, A, m, modo = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; S = P * A * Q; F = []
    for s in range(R):
        r = np.random.default_rng([16, k, A, m, s]); L, M = R16.mundo(r, A, k); X = R16.entradas(r, m, A); Xt = R16.entradas(r, 4000, A)
        if modo == 'raras':      # cambian casillas usadas por algun dato, sorteadas entre todas las usadas y no solo entre las frecuentes
            M = L.copy(); Z = np.zeros((m, P + 1), np.int64); R16.corre(L, X, Z); us = sorted({(i, int(X[t, i + 1]), int(Z[t, i])) for t in range(m) for i in range(P)})
            for j in r.permutation(len(us))[:k]: M[us[j]] = (M[us[j]] + r.integers(1, Q)) % Q
        Z = np.zeros((m, P + 1), np.int64); R16.corre(M, X, Z); Y = Z[:, P].copy(); f = r.random(m) < R16.EPS; Y[f] = (Y[f] + r.integers(1, Q, f.sum())) % Q; U = Z.copy(); R16.corre(L, X, U); nu = len({(i, int(X[t, i + 1]), int(U[t, i])) for t in range(m) for i in range(P)})
        a = R16.repara(L, X, Y, math.log(3 * min(S, m * P)), True); b = R16.repara(L, X, Y, math.log(3 * S), False); c = R16.repara(L, X, Y, math.log(3 * nu), False)
        F.append([R16.error(q, M, Xt) for q in (L, a[0], b[0], c[0])] + [nu, a[1] / 1e3, (b[1] - 3 * S * 0) / 1e3, (b[1] - (S - nu) * 3 * (b[2] + 1)) / 1e3])
    F = np.array(F); d = F[:, 1] - F[:, 3]; e = F[:, 1] - F[:, 2]; u = F.mean(0); print(f'{modo} S={S} m={m}: nada {u[0]:.4f} rastro {u[1]:.4f} todas(precio S) {u[2]:.4f} solo usadas {u[3]:.4f} | rastro-usadas {d.mean():+.4f} +- {1.96*d.std()/R**.5:.4f} | rastro-todas {e.mean():+.4f} +- {1.96*e.std()/R**.5:.4f} | usadas {u[4]:.0f} | trabajo rastro {u[5]:.1f} todas {u[6]:.1f} todas sin mirar las no usadas {u[7]:.1f}', flush=True)
