"""PHI-41/42 (1.347, 903), PHI-49 (4.838, 3.083, 3.924 y 1.934.913) y PHI-50 (4.824, 3.072):
semillas 0..60 y varias formas corrientes de elegir objetivos. Solo cuentan los aciertos dobles."""
from collections import deque
import random, numpy as np
P3 = [(1, 1), (2, 0), (3, 0)]; M = [(9, 0), (4, 0), (2, 2)]
def bfs(ops, p):
    d = {(1, 0): 0}; q = deque([(1, 0)])
    while q:
        a, b = q.popleft()
        for ga, gb in ops:
            t = (ga*a % p, (ga*b+gb) % p)
            if t not in d: d[t] = d[(a, b)]+1; q.append(t)
    return d
T = {p: (bfs(P3, p), bfs(P3+M, p)) for p in (31, 43, 61)}
E = {p: {'bfs3': list(T[p][0]), 'bfs6': list(T[p][1]), 'ab': sorted(T[p][0]), 'ba': sorted(T[p][0], key=lambda s: (s[1], s[0]))} for p in T}
F = {p: {(l, z): [e for e in E[p][l] if not z or e != (1, 0)] for l in E[p] for z in (0, 1)} for p in T}
def gens(s):
    for lst in ('bfs3', 'bfs6', 'ab', 'ba'):
        for sin in (0, 1):
            f = lambda p, k=(lst, sin): F[p][k]
            r = random.Random(s); yield (lst, sin, 'choice'), lambda p, r=r, f=f: (lambda L: r.choice(L))(f(p)) if not sin else r.choice(f(p))
            g = np.random.default_rng(s); yield (lst, sin, 'np'), lambda p, g=g, f=f: (lambda L: L[g.integers(len(L))])(f(p))
    r = random.Random(s); yield 'randrange', lambda p, r=r: (r.randrange(1, p), r.randrange(p))
    r = random.Random(s); yield 'randrange ba', lambda p, r=r: (lambda b: (r.randrange(1, p), b))(r.randrange(p))
    g = np.random.default_rng(s); yield 'np integers', lambda p, g=g: (int(g.integers(1, p)), int(g.integers(p)))
    for L in (8, 10, 12, 14, 16, 20):
        r = random.Random(s)
        def w(p, r=r, L=L):
            a, b = 1, 0
            for _ in range(L): ga, gb = P3[r.randrange(3)]; a, b = ga*a % p, (ga*b+gb) % p
            return a, b
        yield f'palabra {L}', w
METAS = {(1347, 903): 'PHI-41/42', (4838, 3083): 'PHI-49', (4824, 3072): 'PHI-50'}
import sys, time; lo, hi = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time(); pr = 0
for s in [x for x in (42, 41, 49, 50, 48, 40, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 0, 1, 2, 7, 123, 2025, 2026)][lo:hi]:
    if time.time()-t0 > 45: print("corte por tiempo antes de la semilla", s); break
    for nom, g in gens(s):
        o = [g(31) for _ in range(200)]; v = (sum(T[31][0][t] for t in o), sum(T[31][1][t] for t in o)); pr += 1
        if v in METAS: print('DOBLE', METAS[v], s, nom, v)
    for orden in ('bloques', 'intercalado', 'al azar'):
        for nom, g in gens(s):
            if orden == 'bloques': o = [(p, g(p)) for p in (31, 43, 61) for _ in range(200)]
            elif orden == 'intercalado': o = [(p, g(p)) for _ in range(200) for p in (31, 43, 61)]
            else: rr = random.Random(s); o = [(p, g(p)) for p in (rr.choice((31, 43, 61)) for _ in range(600))]
            v = (sum(T[p][0][t] for p, t in o), sum(T[p][1][t] for p, t in o)); pr += 1
            if v in METAS: print('DOBLE', METAS[v], s, orden, nom, v)
print('pruebas', pr)
