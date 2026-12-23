"""PHI-102..107. (1) Coste por circuito de 5 bits AL AZAR con bidireccional en Python puro, para
saber cuando compensa la tabla completa (0,72 s). (2) ¿Mejoran las proyecciones a planos que no
son parejas de columnas? Exacto en GL(4,2): 35 planos frente a 6 parejas. (3) P y PQ dan lo mismo."""
import sys, random, statistics as st
from collections import deque, Counter
from itertools import product
from time import process_time as C
sys.path.insert(0, sys.argv[1])
from b1_gauss import bfs
from b6_cotas_lib import rango
n = 5; OPS = [(i, j) for i in range(n) for j in range(n) if i != j]; ROOT = tuple(1 << i for i in range(n))
def mv(a, i, j): b = list(a); b[i] ^= b[j]; return tuple(b)
def bi(t):
    X = [{ROOT}, {t}]; f = [[ROOT], [t]]; e = k = 0
    if t == ROOT: return 0, 0
    while True:
        s = 0 if len(f[0]) <= len(f[1]) else 1; k += 1; nx = []
        for a in f[s]:
            for i, j in OPS:
                e += 1; b = mv(a, i, j)
                if b not in X[s]:
                    if b in X[1-s]: return k, e
                    X[s].add(b); nx.append(b)
        f[s] = nx
r = random.Random(103); v = []; t0 = C()
while len(v) < 12 and C()-t0 < 20:
    a = tuple(r.getrandbits(n) for _ in range(n))
    if rango(a) == n: t = C(); d, e = bi(a); v.append((d, e, C()-t))
print(f'{len(v)} circuitos de 5 bits al azar: distancia media {st.mean(x[0] for x in v):.2f}, transiciones medias {st.mean(x[1] for x in v):.0f}, CPU media {1000*st.mean(x[2] for x in v):.0f} ms (documento: 20 circuitos en 78,56 ms = 3,9 ms cada uno)')
# (2) y (3)
n = 4; D, _ = bfs(n); pl = {}
for u, w in product(range(1, 16), repeat=2):
    if u != w: pl.setdefault(frozenset((u, w, u ^ w)), []).append((u, w))
OP4 = [(i, j) for i in range(n) for j in range(n) if i != j]
par = lambda x: x.bit_count() & 1
def tab(u, w):
    r = tuple((i_ := 1 << i, (u >> i & 1) | (w >> i & 1) << 1)[1] for i in range(n)); d = {r: 0}; q = deque([r])
    while q:
        a = q.popleft()
        for i, j in OP4:
            b = mv(a, i, j)
            if b not in d: d[b] = d[a]+1; q.append(b)
    return d
def h(a, u, w, d): return d[tuple(par(x & u) | par(x & w) << 1 for x in a)]
est = list(D); H = {}; igual = 0
for k, bs in pl.items():
    u, w = bs[0]; d = tab(u, w); H[k] = [h(a, u, w, d) for a in est]
    u, w = bs[-1]; d = tab(u, w); igual += H[k] == [h(a, u, w, d) for a in est]
print(f'planos {len(pl)}; otra base del mismo plano da la misma cota en {igual}/{len(pl)}')
coord = [k for k in pl if sum(x.bit_count() == 1 for x in k) == 2]
m6 = [max(H[k][i] for k in coord) for i in range(len(est))]; m35 = [max(H[k][i] for k in pl) for i in range(len(est))]
real = [D[a] for a in est]; assert all(x <= y for x, y in zip(m35, real)); N = len(est)
print(f'cota media: 6 parejas {sum(m6)/N:.3f}, 35 planos {sum(m35)/N:.3f}, distancia real {sum(real)/N:.3f}; mejora en {100*sum(x > y for x, y in zip(m35, m6))/N:.1f} % de las matrices')
