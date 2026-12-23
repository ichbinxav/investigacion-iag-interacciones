"""PHI-99..101 con la receta recuperada (semilla 99, A*, desempate por mayor g):
transiciones y TIEMPO, intercalando metodos en orden cambiante. Rivales: bidireccional
que corta al tocar, mapa unico con lecturas, una sola proyeccion por simetria."""
import sys, random, statistics as st
from heapq import heappush, heappop
from collections import deque
from time import process_time as T   # CPU propia: el Mac esta ocupado y el reloj engana
sys.path.insert(0, sys.argv[1])
from b2_gl4 import mapa, pdb, bi, OPS, ROOT, N, mover, filas_distintas
D0, _ = mapa(); est = list(D0); r = random.Random(99); obj = [r.choice(est) for _ in range(100)]
def astar(t, h):
    G = {t: 0}; pq = [(h(t), 0, t)]; e = 0; cerr = set()
    while pq:
        f, mg, a = heappop(pq)
        if a in cerr: continue
        if a == ROOT: return -mg, e
        cerr.add(a); g = 1-mg
        for i, j in OPS:
            e += 1; b = mover(a, i, j)
            if G.get(b, 99) > g: G[b] = g; heappush(pq, (g+h(b), -g, b))
def hp(P):
    M = [(m, d) for m, d in P]
    return lambda a: max(filas_distintas(a), max(d[tuple([x & m for x in a])] for m, d in M))
def memo(h):
    c = {}
    def f(a):
        v = c.get(a)
        if v is None: v = c[a] = h(a)
        return v
    return f
def lote(f): v = [f(t) for t in obj]; return [x[0] for x in v], sum(x[1] for x in v)
P0, _ = pdb()
def con_prep(): P, e = pdb(); x, f = lote(lambda t: astar(t, hp(P))); return x, e+f
def con_mapa(): D, e = mapa(); return [D[t] for t in obj], e
Mx = {'A* filas distintas': lambda: lote(lambda t: astar(t, filas_distintas)),
      'A* filas + 6 proyecciones, sin preparacion': lambda: lote(lambda t: astar(t, hp(P0))),
      'A* filas + 6 proyecciones, con preparacion': con_prep,
      'A* proyecciones con h recordada entre problemas, con prep.': lambda: (lambda P: (lambda h: (lambda z: (z[0], z[1]+15120))(lote(lambda t: astar(t, h))))(memo(hp(P))))(pdb()[0]),
      'bidireccional por capas (PHI-95..98)': lambda: lote(lambda t: bi(t, True)),
      'bidireccional, corta al tocar': lambda: lote(bi),
      'mapa unico + 100 lecturas': con_mapa}
R = {k: [] for k in Mx}; E = {}; o = random.Random(0); ref = [D0[t] for t in obj]
for rep in range(15):
    ks = list(Mx); o.shuffle(ks)
    for k in ks: t0 = T(); x, e = Mx[k](); R[k].append(T()-t0); E[k] = e; assert x == ref
print('distancia media', st.mean(ref)); b = R['A* filas distintas']
for k in Mx:
    raz = sorted(x/y for x, y in zip(R[k], b))
    print(f'{k:60s} trans {E[k]:>7d}  ms mediana {1000*st.median(R[k]):7.1f} min {1000*min(R[k]):7.1f}  razon con filas {raz[7]:.2f} [{raz[1]:.2f}, {raz[13]:.2f}]')
print('documento: 128.904 -> 40.824 transiciones; 107,35 -> 148,29 ms (razon 1,38)')
