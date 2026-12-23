"""La cifra 128.904 (PHI-99..101) salio con A* + cota de filas y semilla 99. ¿Azar o
misma receta? (1) dispersion del total al cambiar los 100 objetivos; (2) cuanto cambia
el total al cambiar el desempate; (3) si con los MISMOS objetivos sale tambien 40.824."""
from heapq import heappush, heappop
from itertools import count
import random, statistics as st, sys
sys.path.insert(0, sys.argv[1])
from b2_gl4 import mapa, pdb, OPS, ROOT, N, mover, filas_distintas
D, _ = mapa(); est = list(D); P, _ = pdb()
from functools import lru_cache
@lru_cache(None)
def h_filas(a): return sum(x != r for x, r in zip(a, ROOT))
@lru_cache(None)
def h_pdb(a): return max(d[tuple([x & m for x in a])] for m, d in P)
@lru_cache(None)
def h_max(a): return max(h_pdb(a), h_filas(a))
VEC = {a: [mover(a, i, j) for i, j in OPS] for a in est}
def astar(t, h, des, corte):
    """des: '-g','+g','fifo','lifo','nada'(compara matriz). corte: 'saca' o 'genera' (para al generar la meta)"""
    c = count(); 
    def cl(g, a):
        k = {'-g': -g, '+g': g, 'fifo': 0, 'lifo': 0, 'nada': 0, '-g fifo': -g, '+g fifo': g}[des]
        n = next(c) if 'fifo' in des else -next(c) if des == 'lifo' else 0
        return (g+h(a), k, n, a, g)
    G = {t: 0}; pq = [cl(0, t)]; e = 0; cerr = set()
    while pq:
        *_, a, g = heappop(pq)
        if a in cerr: continue
        if a == ROOT: return e
        cerr.add(a)
        for b in VEC[a]:
            e += 1
            if G.get(b, 99) > g+1:
                G[b] = g+1
                if corte == 'genera' and b == ROOT: return e
                heappush(pq, cl(g+1, b))
def total(obj, h, des, corte='saca'): return sum(astar(t, h, des, corte) for t in obj)
r = random.Random(1234)
tot = [total([r.choice(est) for _ in range(100)], h_filas, '-g') for _ in range(40)]
print('A* filas, 40 lotes distintos de 100: media', st.mean(tot), 'sd', round(st.pstdev(tot)), 'min', min(tot), 'max', max(tot))
sd = st.pstdev(tot)/12; print('probabilidad de acertar una cifra concreta por azar ~ 1 /', round(sd*2.5066))
r = random.Random(99); obj = [r.choice(est) for _ in range(100)]
print('semilla 99, por desempate y corte (filas | proyecciones | maximo de ambas)')
for corte in ('saca', 'genera'):
    for des in ('-g', '+g', 'fifo', 'lifo', 'nada', '-g fifo', '+g fifo'):
        print(f'{corte:7s}{des:8s}', total(obj, h_filas, des, corte), total(obj, h_pdb, des, corte), total(obj, h_max, des, corte))
