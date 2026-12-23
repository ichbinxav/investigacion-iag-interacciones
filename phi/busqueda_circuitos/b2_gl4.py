"""PHI-95..98 y 99..101 en GL(4,2): mapa unico, bidireccional, A* con proyecciones,
IDA* y tabla. Transiciones y tiempo, intercalando metodos. Python puro (como el
documento, a juzgar por sus microsegundos por transicion)."""
from time import perf_counter as T
from collections import deque
from heapq import heappush, heappop
import random, statistics as st, sys
N = 4; ROOT = tuple(1 << i for i in range(N)); OPS = [(i, j) for i in range(N) for j in range(N) if i != j]

def mapa():
    d = {ROOT: 0}; q = deque([ROOT]); e = 0
    while q:
        a = q.popleft(); k = d[a]+1
        for i, j in OPS:
            e += 1; b = list(a); b[i] ^= b[j]; b = tuple(b)
            if b not in d: d[b] = k; q.append(b)
    return d, e

def mover(a, i, j): b = list(a); b[i] ^= b[j]; return tuple(b)

def uni(t):
    if t == ROOT: return 0, 0
    d = {ROOT: 0}; q = deque([ROOT]); e = 0
    while q:
        a = q.popleft()
        for i, j in OPS:
            e += 1; b = mover(a, i, j)
            if b not in d:
                d[b] = d[a]+1
                if b == t: return d[b], e
                q.append(b)

def bi(t, capa_entera=False):
    if t == ROOT: return 0, 0
    A = {ROOT: 0}; B = {t: 0}; fa = [ROOT]; fb = [t]; da = db = 0; e = 0
    while True:
        lado = len(fa) <= len(fb); nx = []; best = None
        X, Y, f = (A, B, fa) if lado else (B, A, fb)
        if lado: da += 1
        else: db += 1
        for a in f:
            for i, j in OPS:
                e += 1; b = mover(a, i, j)
                if b not in X:
                    X[b] = 1; nx.append(b)
                    if b in Y:
                        if not capa_entera: return da+db, e
                        best = da+db
        if best is not None: return best, e
        if lado: fa = nx
        else: fb = nx

def filas_distintas(a): return sum(x != r for x, r in zip(a, ROOT))
def pdb():
    """seis tablas: distancia de las columnas (c1,c2) a su meta; 210 estados cada una"""
    out = []; e = 0
    for c1 in range(N):
        for c2 in range(c1+1, N):
            m = (1 << c1) | (1 << c2); r = tuple(x & m for x in ROOT); d = {r: 0}; q = deque([r])
            while q:
                a = q.popleft()
                for i, j in OPS:
                    e += 1; b = mover(a, i, j)
                    if b not in d: d[b] = d[a]+1; q.append(b)
            out.append((m, d))
    return out, e

def astar(t, P, H=None):
    """de t a la identidad con h = maximo de las seis proyecciones"""
    def h(a): return max(d[tuple([x & m for x in a])] for m, d in P)
    g = {t: 0}; h0 = h(t); pq = [(h0, 0, t)]; e = 0; cerr = set()
    while pq:
        f, mg, a = heappop(pq); ga = -mg
        if a in cerr: continue
        if a == ROOT: return ga, e
        cerr.add(a)
        for i, j in OPS:
            e += 1; b = mover(a, i, j); gb = ga+1
            if g.get(b, 99) > gb: g[b] = gb; heappush(pq, (gb+h(b), -gb, b))

def astar_filas(t):
    g = {t: 0}; pq = [(filas_distintas(t), 0, t)]; e = 0; cerr = set()
    while pq:
        f, mg, a = heappop(pq); ga = -mg
        if a in cerr: continue
        if a == ROOT: return ga, e
        cerr.add(a)
        for i, j in OPS:
            e += 1; b = mover(a, i, j); gb = ga+1
            if g.get(b, 99) > gb: g[b] = gb; heappush(pq, (gb+filas_distintas(b), -gb, b))

if __name__ == '__main__':
    d, e = mapa(); est = list(d); r = random.Random(99)
    if sys.argv[1] == 'q':
        P, ep = pdb(); print('proyecciones', [len(x[1]) for x in P], 'suma', sum(len(x[1]) for x in P), 'transiciones de preparacion', ep)
        m = [r.choice(est) for _ in range(1500)]
        for nom, f in (('bi corta al tocar', bi), ('bi capa entera', lambda t: bi(t, True))):
            v = [f(t) for t in m]; assert [x[0] for x in v] == [d[t] for t in m]
            mu = st.mean(x[1] for x in v); sd = st.pstdev(x[1] for x in v)
            print(f'{nom}: {mu:.1f} transiciones/objetivo (sd {sd:.0f}); 330.504 equivale a {330504/mu:.1f} objetivos; 128.904 a {128904/mu:.1f}')
        for nom, f in (('A* proyecciones', lambda t: astar(t, P)), ('A* filas', astar_filas)):
            v = [f(t) for t in m[:400]]; assert [x[0] for x in v] == [d[t] for t in m[:400]]
            print(f'{nom}: {st.mean(x[1] for x in v):.1f} transiciones/objetivo; en 100 objetivos {100*st.mean(x[1] for x in v):.0f} (documento 40.824)')
    else:
        obj = [r.choice(est) for _ in range(100)]; R = {}; E = {}
        def anota(k, f):
            t0 = T(); x, e = f(); R.setdefault(k, []).append(T()-t0); E[k] = e; return x
        def lote(f): v = [f(t) for t in obj]; return [x[0] for x in v], sum(x[1] for x in v)
        def con_pdb(): P, ep = pdb(); v = [astar(t, P) for t in obj]; return [x[0] for x in v], ep+sum(x[1] for x in v)
        def con_mapa(): D, e = mapa(); return [D[t] for t in obj], e
        P0, _ = pdb()
        for rep in range(7):
            S = [anota('bidireccional', lambda: lote(bi)), anota('A* proyecciones (sin contar preparacion)', lambda: lote(lambda t: astar(t, P0))),
                 anota('A* proyecciones (con preparacion)', con_pdb), anota('A* filas distintas (sin tablas)', lambda: lote(astar_filas)), anota('mapa unico + 100 lecturas', con_mapa)]
            assert all(s == S[0] for s in S)
        for k in R: print(f'{k:42s} transiciones {E[k]:>7d}  ms mediana {1000*st.median(R[k]):7.1f}  (min {1000*min(R[k]):.1f})  us/trans {1e6*st.median(R[k])/E[k]:.2f}')
        print('documento: 128.904 trans 107,35 ms (0,83 us) -> 40.824 trans 148,29 ms (3,63 us)')
