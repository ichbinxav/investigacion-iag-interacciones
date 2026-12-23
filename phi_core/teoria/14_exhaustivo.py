"""Busca contraejemplos. 1) R^2/Q <= rango <= n en todas las maquinas de Moore de n<=3, 2 mandos, 2 salidas (aritmetica exacta) y en mundos con azar.
2) R/C <= n y R^2/C: contraejemplo a la version ingenua. 3) reparto igual maximiza los distintos. 4) cobertura de los certificados en los peores repartos."""
import itertools, sys, math, os, importlib.util
from fractions import Fraction as Fr
import numpy as np
s = importlib.util.spec_from_file_location('c14', os.path.join(os.path.dirname(os.path.abspath(__file__)), '14_censo.py')); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
def det():
    n_ = casos = mal = igual = 0
    for n in (1, 2, 3):
        for T in itertools.product(range(n), repeat=2 * n):
            for o in itertools.product((0, 1), repeat=n):
                n_ += 1
                for t in range(4):
                    p = {}
                    for h in itertools.product((0, 1), repeat=t):
                        z = 0
                        for a in h: z = T[2 * z + a]
                        p[z] = p.get(z, 0) + 1
                    for k in (1, 2, 3):
                        for w in itertools.product((0, 1), repeat=k):
                            g = {}
                            for z, v in p.items():
                                x = z; y = []
                                for a in w: x = T[2 * x + a]; y.append(o[x])
                                g[tuple(y)] = g.get(tuple(y), 0) + v
                            N = Fr(4 ** t, sum(v * v for v in g.values())); casos += 1; mal += N > n; igual += N == n
    print('exhaustivo sin ruido: maquinas', n_, 'casos', casos, 'violaciones', mal, 'igualdades', igual)
def azar():
    r = np.random.default_rng(0); mal = cr = 0; mx = 0.; ing = 0; tot = 6000
    for _ in range(tot):
        n = int(r.integers(1, 5)); A = 2; O = int(r.integers(2, 4)); a = 10 ** r.uniform(-1.5, 1); P = r.dirichlet([a] * (n * O), (n, A)).reshape(n, A, n, O); t = int(r.integers(0, 5)); k = int(r.integers(1, 4)); b0 = r.dirichlet([1.] * n); w = r.integers(0, A, k)
        F = np.ones((n, 1))
        for u in w[::-1]: F = np.einsum('ijo,jf->iof', P[:, u], F).reshape(n, -1)
        B = []
        for h in itertools.product(range(A), repeat=t):
            b = b0
            for u in h: b = b @ P[:, u].sum(2)
            B.append(b)
        L = np.array(B) @ F; G = L @ L.T; R = np.diag(G).mean(); Q = (G ** 2).mean(); C = G.mean(); N = R * R / Q; mal += N > n + 1e-9; cr += N > np.linalg.matrix_rank(L, 1e-10) + 1e-9; mx = max(mx, N / n); ing += R * R / C > N + 1e-9
    print('con azar:', tot, 'mundos; R2/Q>n:', mal, ' R2/Q>rango:', cr, ' max (R2/Q)/n: %.3f' % mx, ' R2/C>R2/Q:', ing)
    e, M = .01, 10 ** 6; print('version ingenua R/C, 2 estados, uno raro y limpio: R/C = %.1f (>2, falsa)' % ((e + (1 - e) / M) / (e * e + (1 - e) ** 2 / M)))
def ocupa():
    def cola(p, m):
        f = {0: 1.}                                   # mascara de vistos
        for _ in range(m):
            g = {}
            for S, v in f.items():
                for i, x in enumerate(p):
                    if x: g[S | 1 << i] = g.get(S | 1 << i, 0) + v * x
            f = g
        d = np.zeros(len(p) + 1)
        for S, v in f.items(): d[bin(S).count('1')] += v
        return d[::-1].cumsum()[::-1]
    mal = tot = 0
    for n in (2, 3, 4):
        for m in range(1, 7):
            u = cola([1 / n] * n, m)
            for c_ in itertools.product(range(9), repeat=n):
                if sum(c_) == 8 and list(c_) == sorted(c_): tot += 1; mal += (cola([x / 8 for x in c_], m) > u + 1e-12).any()
    print('reparto igual maximiza los distintos: casos', tot, 'violaciones', mal)
def cobertura():
    r = np.random.default_rng(1); print('cobertura (delta .05): fraccion de veces que el certificado supera la verdad')
    for m in ([int(sys.argv[2])] if len(sys.argv) > 2 else (12, 30, 60)):
        for nom, p in [('2', [.5] * 2), ('8', [1 / 8] * 8), ('30', [1 / 30] * 30), ('200', [1 / 200] * 200), ('zipf30', 1 / np.arange(1, 31)), ('1 gordo+100', [.3] + [.007] * 100)]:
            p = np.array(p) / np.sum(p); n = len(p)
            for e in (0., .05):
                f = g = 0; cs = []; K = 6; cod = r.integers(0, 3, (n, K))
                for _ in range(400):
                    z = r.choice(n, m, p=p); Y = []
                    V = np.where(r.random((m, 2, K)) < e, r.integers(0, 3, (m, 2, K)), cod[z][:, None]).tolist(); Y = [(tuple(a), tuple(b)) for a, b in V]
                    q = c.censo(Y, (3, 6))[0]; f += q > n; cs.append(q)
                    if e == 0: g += c.certifica_sin_ruido(m, len({y[0] for y in Y})) > n
                print(f'  m={m:3d} estados={nom:12s} ruido={e:.2f} fallos censo={f / 400:.3f}' + (f' fallos sin_ruido={g / 400:.3f}' if e == 0 else ' ' * 23) + f' certificado mediano={np.median(cs):.0f}')
{'det': det, 'azar': azar, 'ocupa': ocupa, 'cobertura': cobertura}[sys.argv[1]]()
