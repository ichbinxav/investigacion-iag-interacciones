"""PHI-11..20, 41-42 y 49-50: ¿dan 1.347 -> 903 (y 4.838/3.083, 4.824/3.072) alguna semilla
y orden de operadores? Los objetivos se eligen de la lista de estados en orden de hallazgo."""
from collections import deque
from itertools import permutations
import random, numpy as np
def comp(g, f, p): return (g[0]*f[0] % p, (g[0]*f[1]+g[1]) % p)
PRIM = [(1, 1), (2, 0), (3, 0)]; MAC = [(9, 0), (4, 0), (2, 2)]
def bfs(ops, p):
    d = {(1, 0): 0}; q = deque([(1, 0)])
    while q:
        s = q.popleft()
        for g in ops:
            t = comp(g, s, p)
            if t not in d: d[t] = d[s]+1; q.append(t)
    return d
def listas(p):
    d3 = bfs(PRIM, p); d6 = bfs(PRIM+MAC, p); out = {}
    for perm in permutations(PRIM): out['bfs3 '+str(perm)] = list(bfs(perm, p))
    out['bfs6'] = list(d6); out['orden a,b'] = sorted(d3); out['orden b,a'] = sorted(d3, key=lambda s: (s[1], s[0]))
    return d3, d6, out
def muestras(est, s, n):
    r = random.Random(s); yield 'choice', [r.choice(est) for _ in range(n)]
    r = random.Random(s); yield 'sample', r.sample(est, n) if n <= len(est) else []
    r = random.Random(s); yield 'choice sin identidad', [r.choice([e for e in est if e != (1, 0)]) for _ in range(n)]
    g = np.random.default_rng(s); yield 'np integers', [est[i] for i in g.integers(0, len(est), n)]
    r = random.Random(s); yield 'randint a,b', [(r.randint(1, 30), r.randint(0, 30)) for _ in range(n)]
    r = random.Random(s); yield 'randrange a,b', [(r.randrange(1, 31), r.randrange(31)) for _ in range(n)]
d3, d6, L = listas(31)
semillas = list(range(0, 61))+[123, 1234, 2024, 2025, 2026, 1009, 41, 42]
for nom, est in L.items():
    for s in semillas:
        for modo, m in muestras(est, s, 200):
            a = sum(d3[x] for x in m); b = sum(d6[x] for x in m)
            if a == 1347 or b == 903: print('200 problemas', nom, 'semilla', s, modo, a, b, '<<<<< LOS DOS' if (a, b) == (1347, 903) else '')
