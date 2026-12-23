"""PHI-111..113 (version MIA, parametros inventados: solo 'coherente'). 300 busquedas en tres
mundos reversibles escritos como permutaciones de un conjunto: aritmetica (afin mod 31),
logica (puertas NOT/CNOT/Toffoli de 3 bits) y permutaciones (S7 con dos generadores).
Los inversos se APRENDEN invirtiendo la tabla de cada operador (se cobra)."""
import random, statistics as st
from collections import deque
from time import process_time as C
def afin(p=31): return [tuple((a*x+b) % p for x in range(p)) for a, b in ((1, 1), (2, 0), (3, 0))]
def logica():
    g = [tuple(x ^ (1 << t) for x in range(8)) for t in range(3)]
    g += [tuple(x ^ ((x >> c & 1) << t) for x in range(8)) for c in range(3) for t in range(3) if c != t]
    return g+[tuple(x ^ (((x >> a) & (x >> b) & 1) << t) for x in range(8)) for t, a, b in ((0, 1, 2), (1, 0, 2), (2, 0, 1))]
def s7(): return [(1, 0, 2, 3, 4, 5, 6), (1, 2, 3, 4, 5, 6, 0)]
def ap(g, s): return tuple([g[x] for x in s])
def inv(g):
    r = [0]*len(g)
    for i, x in enumerate(g): r[x] = i
    return tuple(r)
def mapa(G):
    I = tuple(range(len(G[0]))); d = {I: 0}; q = deque([I]); e = 0
    while q:
        s = q.popleft(); k = d[s]+1
        for g in G:
            e += 1; t = ap(g, s)
            if t not in d: d[t] = k; q.append(t)
    return d, e
def uni(G, t):
    I = tuple(range(len(t))); d = {I: 0}; q = deque([I]); e = 0
    if t == I: return 0, 0
    while q:
        s = q.popleft()
        for g in G:
            e += 1; u = ap(g, s)
            if u not in d:
                d[u] = d[s]+1
                if u == t: return d[u], e
                q.append(u)
def bi(G, Gi, t):
    I = tuple(range(len(t)))
    if t == I: return 0, 0
    A, B, fa, fb = {I}, {t}, [I], [t]; e = k = 0
    while True:
        k += 1; X, Y, f, H = (A, B, fa, G) if len(fa) <= len(fb) else (B, A, fb, Gi); nx = []
        for s in f:
            for g in H:
                e += 1; u = ap(g, s)
                if u not in X:
                    if u in Y: return k, e
                    X.add(u); nx.append(u)
        if X is A: fa = nx
        else: fb = nx
r = random.Random(111); tot = {}
for nom, G in (('aritmetica mod 31', afin()), ('logica 3 bits', logica()), ('permutaciones S7', s7())):
    D, _ = mapa(G); est = list(D); ob = [r.choice(est) for _ in range(100)]; ref = [D[t] for t in ob]; R = {}; E = {}
    def an(k, f): t0 = C(); x, e = f(); R.setdefault(k, []).append(C()-t0); E[k] = e; assert x == ref
    def fu(): v = [uni(G, t) for t in ob]; return [x[0] for x in v], sum(x[1] for x in v)
    def fb(): Gi = [inv(g) for g in G]; v = [bi(G, Gi, t) for t in ob]; return [x[0] for x in v], sum(x[1] for x in v)+sum(map(len, G))
    def fm(): d, e = mapa(G); return [d[t] for t in ob], e
    for _ in range(3): an('una direccion', fu); an('dos direcciones + aprender inversos', fb); an('mapa unico + lecturas', fm)
    print(f'{nom}: {len(D)} estados, {len(G)} operadores, distancia media {st.mean(ref):.2f}')
    for k in R: tot.setdefault(k, [0, 0]); tot[k][0] += E[k]; tot[k][1] += st.median(R[k]); print(f'   {k:38s} {E[k]:>9d} evaluaciones {1000*st.median(R[k]):8.1f} ms')
for k, v in tot.items(): print(f'TOTAL {k:38s} {v[0]:>9d} evaluaciones {1000*v[1]:8.1f} ms')
print('documento: 826.836 -> 129.348 (x6,39) y 160,5 -> 32,2 ms (x4,98)')
