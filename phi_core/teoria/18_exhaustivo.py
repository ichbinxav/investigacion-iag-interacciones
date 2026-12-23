"""Busca contraejemplos de los teoremas de 18.md en casos pequenos, todos. Sin numeros sueltos: cada prueba compara el teorema con otra cuenta independiente."""
import itertools as it, math
import numpy as np
F = list(it.product(range(3), repeat=2)); orb = [min(tuple((a + g) % 3 for a in f) for g in range(3)) for f in F]     # filas X={0,1} -> Z3
def conducta(T, sal, n=3):
    "todas las salidas para todas las palabras de mandos v hasta largo n; sal[q][v] = fila"
    r = []
    for w in it.product((0, 1), repeat=n):
        q = 0
        for v in w: r.append(sal[q][v]); q = T[q][v]
    return tuple(r)
def t1():
    cubre = [{j for j in range(9) if orb[j] == orb[i]} for i in range(9)]; mal = tot = 0; k1 = set(); una = set(); TT = [((a, b), (c, d)) for a, b, c, d in it.product((0, 1), repeat=4)]; memo = {}
    for T in TT:
        alc = {0} | {T[0][v] for v in (0, 1)}
        for s in it.product(range(9), repeat=4):
            fil = frozenset(s[2 * q + v] for q in alc for v in (0, 1)); kap = len({orb[f] for f in fil})
            if fil not in memo: memo[fil] = next(K for K in range(1, 5) if any(fil <= set().union(*(cubre[p] for p in P)) for P in it.combinations(range(9), K)))
            tot += 1; mal += memo[fil] != kap; c = conducta(T, ((s[0], s[1]), (s[2], s[3])))
            if kap == 1: k1.add(c)
            if c == c[:1] + c[1:] and len({(c[3 * i + t], w[t]) for i, w in enumerate(it.product((0, 1), repeat=3)) for t in range(3)}) == 2: una.add(c)
    idx = {f: i for i, f in enumerate(F)}; mas = lambda i, g: idx[tuple((a + g) % 3 for a in F[i])]
    cos = {conducta(T, ((mas(f, g[0]), mas(f, g[1])), (mas(f, g[2]), mas(f, g[3])))) for T in TT for f in range(9) for g in it.product(range(3), repeat=4)}
    cos1 = {conducta(((0, 0), (0, 0)), ((mas(P[a // 3], a % 3), mas(P[b // 3], b % 3)),) * 2) for P in it.product(range(9), repeat=2) for a in range(6) for b in range(6)}
    print('T1 mundos', tot, 'piezas minimas distintas de kappa:', mal, '| conductas con kappa=1:', len(k1), 'cosidas con 1 pieza:', len(cos), 'iguales', k1 == cos, '| de un estado:', len(una), 'cosidas con 1 estado:', len(cos1), 'iguales', una == cos1)
def t3():
    for m, tope in ((4, 3), (6, 2)):
        mal = tot = ciegos = 0
        for mu in it.product(range(tope + 1), repeat=m):
            if not sum(mu): continue
            H = {h for h in range(m) if all(mu[(i - h) % m] == mu[i] for i in range(m))}; tr = [tuple(mu[(i - c) % m] for i in range(m)) for c in range(m)]
            for f in it.product(range(m), repeat=2):                                             # f(x0)=0
                ver = [tr[0], tr[f[0]], tr[f[1]]]; comp = set()
                for g in it.product(range(m), repeat=2):                                         # existe otro reparto nu con nu + g(x) = lo visto?
                    if tuple(ver[1][(i + g[0]) % m] for i in range(m)) == ver[0] and tuple(ver[2][(i + g[1]) % m] for i in range(m)) == ver[0]: comp.add(g)
                tot += 1; mal += comp != {((f[0] + a) % m, (f[1] + b) % m) for a in H for b in H}; ciegos += len(H) == m
        print(f'T3 Z{m}: casos', tot, 'fallos', mal, '| totalmente ciegos', ciegos)
def t4():
    r = np.random.default_rng(0); mal = 0
    for _ in range(20000):
        M, n = int(r.integers(2, 7)), 20; B = r.dirichlet(np.ones(M) * r.uniform(.05, 2), n); A = r.exponential(1, (n, M)) ** 3 + 1e-12; J = B * A; i = J.argmax(1); L = -np.log(J.sum(1)).sum(); S = -np.log(J[np.arange(n), i]).sum(); mal += not (S - n * math.log(M) - 1e-9 <= L <= S + 1e-9)
    print('T4 casos 20000 fuera de la cota:', mal)
def t5():
    "mundo sin ley: 32 candidatos inventados con pocos datos y comprobados aparte; y una ley cierta larga (B bits)"
    r = np.random.default_rng(1); V, na, nv, R = 3, 20, 100, 4000; falsas = 0
    for _ in range(R):
        yv = r.integers(V, size=nv); ya = r.integers(V, size=na); best = -9.
        for c in range(32):
            xa, xv = r.integers(4, size=na), r.integers(4, size=nv); n = np.full((4, V), .5); np.add.at(n, (xa, ya), 1); p = n / n.sum(1, keepdims=True); best = max(best, np.log(p[xv, yv] * V).sum())
        falsas += best > math.log(32) + math.log(20)
    print('T5 mundos sin ley', R, 'aceptados en falso con precio log 32 + log 20:', falsas / R, '(cota 0.05)')
    for B in (100, 500, 1500):
        s = '';
        for nv in (10, 25, 50, 100):
            g = math.log(3 * .9); m = math.log(3 * .05); x = r.random((4000, nv)) < .9; e = np.where(x, g, m).sum(1); s += f' {nv}: {np.mean(e > .1 * B * math.log(2)):.2f}/{np.mean(e > math.log(32) + math.log(20)):.2f}'
        print(f'   ley cierta de {B} bits, aceptada con 0,1*bits / con precio por turno, segun datos aparte:{s}')
t1(); t3(); t4(); t5()
