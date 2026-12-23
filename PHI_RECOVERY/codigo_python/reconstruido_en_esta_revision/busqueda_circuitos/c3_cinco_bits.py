"""PHI-102..103: ¿alguna receta corriente da 28.800 y 3.330 consultas en 20 circuitos de
5 bits? A*, IDA* y busqueda en profundidad acotada, semillas 102, 103, 42; palabras de L puertas."""
import sys, random
from heapq import heappush, heappop
from functools import lru_cache
sys.path.insert(0, sys.argv[1])
from b6_cotas_lib import proy
n = 5; OPS = [(i, j) for i in range(n) for j in range(n) if i != j]; ROOT = tuple(1 << i for i in range(n)); d2, _ = proy(n)
PARES = [(a, b) for a in range(n) for b in range(a+1, n)]
@lru_cache(300000)
def hs(a):
    out = []
    for c1, c2 in PARES:
        v = [(x >> c1 & 1) | (x >> c2 & 1) << 1 for x in a]
        out.append(d2[(v[c1], v[c2])+tuple(v[k] for k in range(n) if k != c1 and k != c2)])
    return tuple(out)
def mv(a, i, j): b = list(a); b[i] ^= b[j]; return tuple(b)
class Tope(Exception): pass
def cuenta(H, lim, acc):
    """acc = [estados evaluados, consultas con salida temprana]"""
    acc[0] += 1
    if acc[0] > 6000: raise Tope
    for k, h in enumerate(H, 1):
        if h > lim: acc[1] += k; return False
    acc[1] += len(H); return True
def astar(t, B, acc, donde):
    G = {t: 0}; cuenta(hs(t), B, acc); pq = [(max(hs(t)), 0, t)]; C = set()
    while pq:
        f, mg, a = heappop(pq)
        if a in C: continue
        if a == ROOT: return -mg
        C.add(a); g = 1-mg
        for i, j in OPS:
            b = mv(a, i, j); nuevo = G.get(b, 99) > g
            if donde == 'todos' or nuevo:
                viva = cuenta(hs(b), B-g, acc)
                if nuevo and viva: G[b] = g; heappush(pq, (g+max(hs(b)), -g, b))
def ida(t, B, acc, visto, desde):
    best = {}
    def dfs(a, g, lim, prev):
        if not cuenta(hs(a), lim-g, acc): return False
        if a == ROOT: return True
        if g >= lim: return False
        for i, j in OPS:
            if visto and (i, j) == prev: continue
            b = mv(a, i, j)
            if dfs(b, g+1, lim, (i, j)): return True
        return False
    lim = max(hs(t)) if desde == 'h' else (B if desde == 'B' else 0)
    while not dfs(t, 0, lim, None): lim += 1
    return lim
def objs(s, L, modo):
    r = random.Random(s); out = []
    for _ in range(20):
        a = ROOT
        for _ in range(L):
            i, j = r.choice(OPS) if modo == 'choice' else r.sample(range(n), 2); a = mv(a, i, j)
        out.append(a)
    return out
VAR = {f'A* {w}': (lambda t, B, acc, w=w: astar(t, B, acc, w)) for w in ('todos', 'nuevos')}
for v in (True, False):
    for de in ('h', 'B', '0'): VAR[f'IDA* sin deshacer={v} desde {de}'] = lambda t, B, acc, v=v, de=de: ida(t, B, acc, v, de)
for s in (102, 103, 42):
    for modo in ('choice', 'sample'):
        for L in range(3, 11):
            o = objs(s, L, modo); fila = []
            for nom, f in VAR.items():
                acc = [0, 0]
                try:
                    for t in o: f(t, L, acc)
                except (Tope, RecursionError): fila.append('-'); continue
                fila.append(f'{acc[0]*10}/{acc[1]}')
                if acc[0] == 2880 or acc[1] == 3330: print('*** ', s, modo, L, nom, acc)
            print(s, modo, L, *fila, flush=True)
