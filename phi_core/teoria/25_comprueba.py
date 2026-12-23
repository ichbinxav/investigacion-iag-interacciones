"""Comprobaciones de teoria/25.md. Uso: 25_comprueba.py [1..5]"""
import sys, itertools as I, math
from fractions import Fraction as Q
import numpy as np
def competente(f, w, metas):
    "todo plan optimo segun f es optimo de verdad en w, para cada meta binaria S (conjunto bueno)"
    for S in metas:
        a = [x in S for x in f]; b = [x in S for x in w]
        if not any(b): continue                         # en w nada la cumple: todo plan es optimo
        if not any(a): return False                     # f cree que da igual: algun plan malo cuela
        if any(x and not y for x, y in zip(a, b)): return False
    return True
def uno():
    "T1: k metas fijan el significado <=> cada resultado cumple un conjunto de metas y son anticadena"
    for nO, nP in ((2, 3), (3, 4)):
        F = list(I.product(range(nO), repeat=nP)); W = [w for w in F if len(set(w)) == nO]; sub = [frozenset(c) for r in range(nO + 1) for c in I.combinations(range(nO), r)]
        mal = tot = 0; minimo = None
        for k in range(0, len(sub) + 1):
            for G in I.combinations(sub, k):
                t = [frozenset(j for j, S in enumerate(G) if o in S) for o in range(nO)]
                anti = all(not t[a] <= t[b] for a in range(nO) for b in range(nO) if a != b)
                fija = all(f == w or not competente(f, w, G) for w in W for f in F)
                tot += 1; mal += anti != fija
                if fija and minimo is None: minimo = k
        print('T1 resultados', nO, 'planes', nP, 'familias', tot, 'fallos', mal, 'minimo de metas', minimo, 'Sperner', next(k for k in range(9) if math.comb(k, k // 2) >= nO))
def dos():
    "la perdida ingenua D (sin esfuerzo) no es simetrica ni cumple la triangular; con esfuerzo = oscilacion"
    F = np.array(list(I.product(range(3), repeat=3)), float); n = len(F)       # coste = salida
    D = np.array([[max(w[p] for p in range(3) if f[p] == f.min()) - w.min() for w in F] for f in F])
    O = np.array([[np.ptp(w - f) for w in F] for f in F])
    tri = sum(D[a, c] > D[a, b] + D[b, c] for a in range(n) for b in range(n) for c in range(n))
    print('T2 D asimetrica en', int((D != D.T).sum() // 2), 'de', n * (n - 1) // 2, 'pares; rompe la triangular en', int(tri), 'de', n ** 3, '; D<=osc siempre', bool((D <= O).all()))
    b = 0
    for f in F:
        for w in F:
            m = 0.
            for p in range(3):
                for q in range(3):
                    c = np.full(3, 99.); c[p] = -f[p]; c[q] = -f[q]            # iguala p y q segun f y encarece el resto
                    m = max(m, (w + c)[p] - (w + c).min())
            b += abs(m - np.ptp(w - f)) > 1e-9
    print('T2 esfuerzo por plan: fallos de perdida maxima = oscilacion', b, 'de', n * n)
def tres():
    "T3: con esfuerzo por paso, osc/T <= D_paso <= osc; ejemplo exacto"
    from scipy.optimize import linprog
    def Dp(F, e, P, T):
        X = np.zeros((len(P), 2 * T))
        for i, p in enumerate(P):
            for t, u in enumerate(p): X[i, 2 * t + u] = 1
        m = 0.
        for a in range(len(P)):
            for b in range(len(P)):
                if a == b or e[a] - e[b] <= m + 1e-9: continue
                r = linprog(X[b] - X[a], A_ub=X[a] - X, b_ub=F - F[a], bounds=[(None, None)] * (2 * T), method='highs')
                m = max(m, -r.fun + F[a] - F[b] + e[a] - e[b])
        return m
    r = np.random.default_rng(0)
    for T, N in ((2, 60), (3, 12)):
        P = list(I.product((0, 1), repeat=T)); q = []
        for _ in range(N): F = r.random(len(P)) * 2; e = r.random(len(P)); q.append(Dp(F, e, P, T) / np.ptp(e))
        s = np.array([sum(p) for p in P], float)
        print('T3 T', T, 'cociente D_paso/osc al azar min %.3f max %.3f' % (min(q), max(q)), '; ejemplo extremo %.4f' % Dp(s ** 2, s / T, P, T), 'esperado %.4f' % (1 / T))
def producto(r, n, k, vm):
    d = r.integers(0, n, (2, n, k)); v = r.integers(0, vm, (2, n)); ver = {(0, 0): 0}; A = []; L = [(0, 0)]
    for z in L:
        for u in range(k):
            y = (int(d[0][z[0]][u]), int(d[1][z[1]][u]))
            if y not in ver: ver[y] = len(L); L.append(y)
            A.append((ver[z], ver[y], int(v[1][y[1]] - v[0][y[0]])))
    return len(L), A
def osc(N, A, T):
    M = np.full(N, -1e9); m = np.full(N, 1e9); M[0] = m[0] = 0; s = []
    for _ in range(T):
        a = np.full(N, -1e9); b = np.full(N, 1e9)
        for i, j, w in A: a[j] = max(a[j], M[i] + w); b[j] = min(b[j], m[i] + w)
        M, m = a, b; s.append(M.max() - m.min())
    return s
def karp(N, A):
    "mayor media de ciclo alcanzable, exacta"
    d = [[None] * N for _ in range(N + 1)]; d[0] = [0] * N
    for k in range(N):
        for i, j, w in A:
            if d[k][i] is not None and (d[k + 1][j] is None or d[k + 1][j] < d[k][i] + w): d[k + 1][j] = d[k][i] + w
    return max(min(Q(d[N][v] - d[k][v], N - k) for k in range(N) if d[k][v] is not None) for v in range(N) if d[N][v] is not None)
def cuatro():
    "T4: acotada o lineal, y sus constantes"
    r = np.random.default_rng(1); ac = li = mal = 0; minD = 9
    for i in range(400):
        N, A = producto(r, int(r.integers(1, 4)), 2, 2 if i % 2 else 3); w = [a[2] for a in A]; R = max(w) - min(w); g = karp(N, A) + karp(N, [(a, b, -c) for a, b, c in A]); s = osc(N, A, 80)
        if g == 0: ac += 1; mal += max(s) > (N - 1) * R
        else: li += 1; minD = min(minD, g * N * max(1, N - 1)); mal += any(x < float(g) * (t + 1) - 4 * (N - 1) * R - 1e-9 for t, x in enumerate(s)) or g * N * max(1, N - 1) < 1
    print('T4 pares', ac + li, 'acotados', ac, 'lineales', li, 'fallos', mal, 'menor hueco*N(N-1)', minD)
def cinco():
    "elegir con que ley actuar: por error, por error centrado o por oscilacion; pocos datos"
    T = 6; P = np.array(list(I.product((0, 1), repeat=T)))
    def tabla(d, v):
        x = np.zeros(64, int); s = np.zeros(64)
        for t in range(T): x = d[x, P[:, t]]; s += v[x]
        return s
    for b in (0., .1, .5):
        r = np.random.default_rng(2); X = []
        for _ in range(3000):
            d = r.integers(0, 5, (5, 2)); v = r.random(5); w = tabla(d, v); C = []
            for _ in range(6):
                q = d.copy()
                for _ in range(int(r.integers(1, 4))): q[r.integers(5), r.integers(2)] = r.integers(5)
                C.append(tabla(q, v) + T * b * r.normal())
            m = r.choice(64, 8, replace=False); E = np.array([(w + r.normal(0, .1, 64))[m] - c[m] for c in C]); c = (r.random((T, 2))[np.arange(T), P]).sum(1)
            R = np.array([(w - c)[np.argmax(f - c)] for f in C]); R = (w - c).max() - R
            X.append([R[np.argmin((E ** 2).mean(1))], R[np.argmin(E.var(1))], R[np.argmin(np.ptp(E, 1))], R.mean(), R.min()])
        X = np.array(X); dif = X[:, 0] - X[:, 1]
        print('M5 sesgo', b, 'perdida media: error %.4f centrado %.4f oscilacion %.4f azar %.4f mejor posible %.4f' % tuple(X.mean(0)), '; error-centrado %.4f +- %.4f' % (dif.mean(), 2 * dif.std() / len(dif) ** .5))
for k in (sys.argv[1:] or '12345'): {'1': uno, '2': dos, '3': tres, '4': cuatro, '5': cinco}[k]()
