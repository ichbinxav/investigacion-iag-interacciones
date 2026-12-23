"""PHI-21. Uni frente a bidireccional, y rivales: mitad compartida entre objetivos,
tabla completa, y plegado algebraico. Operadores SUPUESTOS: x+1, 2x, 3x (los de PHI-11..20).
Objetivos: palabras al azar de longitud L (el documento solo dice 'objetivos cortos')."""
from time import perf_counter as T
from collections import deque
import random, statistics as st, sys
import numpy as np
p = 1009; OPS = [(1, 1), (2, 0), (3, 0)]
INV = [(pow(a, -1, p), (-pow(a, -1, p)*b) % p) for a, b in OPS]

def uni(t):
    if t == (1, 0): return 0, 0
    d = {(1, 0): 0}; q = deque([(1, 0)]); e = 0
    while q:
        s = q.popleft(); a, b = s
        for ga, gb in OPS:
            e += 1; n = (ga*a % p, (ga*b+gb) % p)
            if n not in d:
                d[n] = d[s]+1
                if n == t: return d[n], e
                q.append(n)
    return None, e

def bi(t):
    """Por capas, expande siempre la frontera menor; acaba con garantia de optimo."""
    if t == (1, 0): return 0, 0
    A = {(1, 0): 0}; B = {t: 0}; fa = [(1, 0)]; fb = [t]; e = 0; da = db = 0
    while fa and fb:
        if len(fa) <= len(fb):
            nx = []; da += 1; hit = False
            for a, b in fa:
                for ga, gb in OPS:
                    e += 1; n = (ga*a % p, (ga*b+gb) % p)
                    if n not in A:
                        A[n] = da; nx.append(n)
                        if n in B: return da+db, e
            fa = nx
        else:
            nx = []; db += 1
            for a, b in fb:
                for ga, gb in INV:
                    e += 1; n = (ga*a % p, (ga*b+gb) % p)
                    if n not in B:
                        B[n] = db; nx.append(n)
                        if n in A: return da+db, e
            fb = nx
    return None, e

def bola(r):
    A = {(1, 0): 0}; f = [(1, 0)]; e = 0
    for k in range(1, r+1):
        nx = []
        for a, b in f:
            for ga, gb in OPS:
                e += 1; n = (ga*a % p, (ga*b+gb) % p)
                if n not in A: A[n] = k; nx.append(n)
        f = nx
    return A, e

def con_bola(t, A, r):
    if t in A: return A[t], 0
    B = {t}; f = [t]; e = 0; k = 0
    while f:
        k += 1; nx = []; best = None
        for a, b in f:
            for ga, gb in INV:
                e += 1; n = (ga*a % p, (ga*b+gb) % p)
                if n not in B:
                    B.add(n); nx.append(n)
                    if n in A: return k+A[n], e     # n esta en la capa r exacta: optimo
        f = nx
    return None, e

def tabla():
    dist = np.full(p*p, -1, np.int8); fr = np.array([p]); dist[fr] = 0; k = 0; e = 0
    while len(fr):
        a, b = fr//p, fr % p; k += 1; e += 3*len(fr)
        nx = np.concatenate([(ga*a % p)*p+(ga*b+gb) % p for ga, gb in OPS])
        nx = nx[dist[nx] < 0]; dist[nx] = k; nx = nx[np.argsort(nx, kind='stable')]
        fr = nx[np.r_[True, nx[1:] != nx[:-1]]] if len(nx) else nx
    return dist, e

def objetivos(L, n, r):
    out = []
    for _ in range(n):
        s = (1, 0)
        for _ in range(L if isinstance(L, int) else r.randint(*L)):
            ga, gb = r.choice(OPS); s = (ga*s[0] % p, (ga*s[1]+gb) % p)
        out.append(s)
    return out

if __name__ == '__main__':
    if sys.argv[1] == 'L':
        r = random.Random(21)
        print('L   dist  uni/40   bi/40   razon   (documento: 1.396.119  26.058  53,6)')
        for L in (8, 10, 11, 12, 13, 14, 15, 16, (6, 14), (8, 16), (5, 15)):
            obj = objetivos(L, 120, r); u = [uni(t) for t in obj]; b = [bi(t) for t in obj]
            assert [x[0] for x in u] == [x[0] for x in b]
            U = sum(x[1] for x in u)/3; Bq = sum(x[1] for x in b)/3
            print(L, round(st.mean(x[0] for x in u), 2), round(U), round(Bq), round(U/Bq, 1), flush=True)
    else:
        r = random.Random(5); L = 14; obj = objetivos(L, 40, r); R = {k: [] for k in ('uni', 'bi', 'mitad compartida r=7', 'tabla numpy + 40 lecturas')}; E = {}
        for rep in range(5):
            t0 = T(); u = [uni(t) for t in obj]; R['uni'].append(T()-t0); E['uni'] = sum(x[1] for x in u)
            t0 = T(); b = [bi(t) for t in obj]; R['bi'].append(T()-t0); E['bi'] = sum(x[1] for x in b)
            t0 = T(); A, e = bola(7); c = [con_bola(t, A, 7) for t in obj]; R['mitad compartida r=7'].append(T()-t0); E['mitad compartida r=7'] = e+sum(x[1] for x in c)
            t0 = T(); D, e = tabla(); d = [int(D[a*p+b]) for a, b in obj]; R['tabla numpy + 40 lecturas'].append(T()-t0); E['tabla numpy + 40 lecturas'] = e
            assert [x[0] for x in u] == [x[0] for x in b] == [x[0] for x in c] == d
        print('L', L, 'distancia media', st.mean(d))
        for k in R: print(f'{k:28s} evaluaciones {E[k]:>9d}  ms mediana {1000*st.median(R[k]):8.2f}  us/eval {1e6*st.median(R[k])/E[k]:.3f}')
