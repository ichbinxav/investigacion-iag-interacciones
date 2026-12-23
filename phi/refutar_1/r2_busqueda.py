"""Refutacion: PHI-21 (dos cifras a la vez), tiempos de PHI-99..101, tabla completa de 5 bits, tabla de 106 casos, 52.277 y 6.396."""
import random, heapq, itertools, statistics as st, sys, numpy as np
from collections import deque
from time import process_time as C, perf_counter as T
from numba import njit
print('--- PHI-21'); p = 1009; F = ((1, 1), (2, 0), (3, 0)); IF = [(pow(a, -1, p), -b*pow(a, -1, p) % p) for a, b in F]
def pon(g, s): return (g[0]*s[0] % p, (g[0]*s[1]+g[1]) % p)      # aplicar g despues de s
def palabras(sem, k=40, L=12):
    r = random.Random(sem); o = []
    for _ in range(k):
        s = (1, 0)
        for _ in range(L): s = pon(F[r.randrange(3)], s)
        o.append(s)
    return o
def anchura(t):
    d = {(1, 0): 0}; q = deque([(1, 0)]); e = 0
    while True:
        s = q.popleft()
        if s == t: return d[s], e
        for g in F:
            e += 1; n = pon(g, s)
            if n not in d: d[n] = d[s]+1; q.append(n)
def doble(t):
    if t == (1, 0): return 0, 0
    L, Rr = {(1, 0)}, {t}; f, g = [(1, 0)], [t]; e = k = 0
    while True:
        k += 1; nx = []; hit = False; izq = len(f) <= len(g); X, Y, fr, G = (L, Rr, f, F) if izq else (Rr, L, g, IF)
        for s in fr:
            for h in G:
                e += 1; n = pon(h, s)
                if n not in X: X.add(n); nx.append(n); hit |= n in Y
        if hit: return k, e
        if izq: f = nx
        else: g = nx
ob = palabras(42); a = [anchura(t) for t in ob]; b = [doble(t) for t in ob]; assert [x[0] for x in a] == [x[0] for x in b]
print('semilla 42:', sum(x[1] for x in a), sum(x[1] for x in b), 'distancia media', st.mean(x[0] for x in a))
otras = [sum(doble(t)[1] for t in palabras(s)) for s in range(300)]; print('bidireccional con otras 300 semillas: media', st.mean(otras), 'sd', round(st.pstdev(otras)), 'cuantas dan 26.058:', otras.count(26058))
v = sum(pow(2, k, m) == 1 and 0 for m in (31,) for k in (1,)); print('6.396 =', 31*30+43*42+61*60, '| 19188/3, 38376/6, 25584/4 =', 19188/3, 38376/6, 25584/4)
print('--- PHI-99..101 en tiempo, todo calculado al vuelo en Python')
O = [(i, j) for i in range(4) for j in range(4) if i != j]; I = (1, 2, 4, 8)
def mapa():
    d = {I: 0}; q = [I]
    for a in q:
        for i, j in O:
            b = list(a); b[i] ^= b[j]; b = tuple(b)
            if b not in d: d[b] = d[a]+1; q.append(b)
    return d, q
D, est = mapa()
def hfil(a): return (a[0] != 1)+(a[1] != 2)+(a[2] != 4)+(a[3] != 8)
def tablas():
    P = []
    for m in (3, 5, 9, 6, 10, 12):
        r = tuple(x & m for x in I); z = {r: 0}; q = [r]
        for a in q:
            for i, j in O:
                b = list(a); b[i] ^= b[j]; b = tuple(b)
                if b not in z: z[b] = z[a]+1; q.append(b)
        P.append((m, z))
    return P
def astar(t, h):
    g = {t: 0}; q = [(h(t), 0, t)]; cer = set(); e = 0
    while True:
        f, mg, a = heapq.heappop(q)
        if a in cer: continue
        if a == I: return -mg, e
        cer.add(a)
        for i, j in O:
            e += 1; b = list(a); b[i] ^= b[j]; b = tuple(b)
            if g.get(b, 99) > 1-mg: g[b] = 1-mg; heapq.heappush(q, (1-mg+h(b), mg-1, b))
def bi(t):
    if t == I: return 0, 0
    X, Y = {I}, {t}; f, g = [I], [t]; e = k = 0
    while True:
        k += 1; nx = []; iz = len(f) <= len(g); A, B, fr = (X, Y, f) if iz else (Y, X, g)
        for a in fr:
            for i, j in O:
                e += 1; b = list(a); b[i] ^= b[j]; b = tuple(b)
                if b not in A:
                    if b in B: return k, e
                    A.add(b); nx.append(b)
        if iz: f = nx
        else: g = nx
r = random.Random(99); L = [r.choice(est) for _ in range(100)]
def con_proy(prep=True):
    P = tablas(); h = lambda a: max(hfil(a), *[z[(a[0] & m, a[1] & m, a[2] & m, a[3] & m)] for m, z in P]); return [astar(t, h) for t in L]
def con_proy_memo():
    P = tablas(); M = {}
    def h(a):
        x = M.get(a)
        if x is None: x = M[a] = max(hfil(a), *[z[(a[0] & m, a[1] & m, a[2] & m, a[3] & m)] for m, z in P])
        return x
    return [astar(t, h) for t in L]
met = {'A* filas': lambda: [astar(t, hfil) for t in L], 'A* + 6 proyecciones (con preparar)': con_proy, 'igual, recordando la cota': con_proy_memo, 'bidireccional al tocar': lambda: [bi(t) for t in L], 'mapa entero + 100 lecturas': lambda: (lambda d: [(d[t], 0) for t in L])(mapa()[0])}
R = {k: [] for k in met}; E = {}
for _ in range(7):
    for k in random.sample(list(met), len(met)):
        t = C(); x = met[k](); R[k].append(C()-t); E[k] = sum(y[1] for y in x); assert [y[0] for y in x] == [D[t] for t in L]
b0 = st.median(R['A* filas'])
for k in met: print(f'  {k:36s} transiciones {E[k]:>7d}  {1e3*st.median(R[k]):7.1f} ms  razon {st.median(R[k])/b0:.2f} (min/max {min(R[k])/b0:.2f}/{max(R[k])/b0:.2f})')
print('--- 5 bits completos')
@njit
def todo(n, N):
    d = np.full(1 << (n*n), 255, np.uint8); q = np.empty(N, np.int32); s = 0
    for i in range(n): s |= 1 << (i*n+i)
    d[s] = 0; q[0] = s; w = 1; m = (1 << n)-1
    for x in range(N):
        a = q[x]; k = d[a]+1
        for i in range(n):
            for j in range(n):
                if i != j:
                    b = a ^ (((a >> (j*n)) & m) << (i*n))
                    if d[b] == 255: d[b] = k; q[w] = b; w += 1
    return w, d[q[N-1]], d
todo(3, 168); t = C(); w, mx, d = todo(5, 9999360); print('GL(5,2):', w, 'estados, distancia maxima', mx, f'{C()-t:.2f} s CPU'); print('  reparto', np.bincount(d[d < 255]).tolist())
del d
print('--- cota por parejas de columnas: tabla pequena aprendida en 5 bits')
@njit
def proy(n):
    """estado = n filas de 2 bits; distancia minima a la proyeccion de la identidad"""
    N = 1 << (2*n); d = np.full(N, 255, np.uint8); q = np.empty(N, np.int32); s = 1 | 2 << 2; d[s] = 0; q[0] = s; w = 1; x = 0
    while x < w:
        a = q[x]; x += 1
        for j in range(n):
            v = (a >> (2*j)) & 3
            if v:
                for i in range(n):
                    if i != j:
                        b = a ^ (v << (2*i))
                        if d[b] == 255: d[b] = d[a]+1; q[w] = b; w += 1
    return d, w
def clave(a, n):
    v = [(a >> 2*i) & 3 for i in range(n)]; return (v[0], v[1], *sorted(set(v[2:])-{0})), (v[0] != 1)+(v[1] != 2)+sum(x != 0 for x in v[2:])
d5, w5 = proy(5); tab = {}
for a in np.flatnonzero(d5 < 255).tolist():
    k, f = clave(a, 5); x = int(d5[a])-f; assert tab.setdefault(k, x) == x
print('  casos', len(tab), 'valores', set(tab.values()), 'estados 5 bits', w5)
for n in (3, 4, 6, 7, 8, 9):
    t = C(); dn, wn = proy(n); t = C()-t; mal = 0
    for a in np.flatnonzero(dn < 255).tolist():
        k, f = clave(a, n); mal += k not in tab or tab[k]+f != dn[a]
    print(f'  {n} bits: {wn} estados, {mal} errores, tabla de una pareja en numba {1e3*t:.1f} ms; las {n*(n-1)//2} parejas {1e3*t*n*(n-1)/2:.0f} ms')
def esfera(n, r):
    s = {tuple(1 << i for i in range(n))}; c = list(s); o = [1]
    for _ in range(r):
        x = []
        for a in c:
            for i in range(n):
                for j in range(n):
                    if i != j:
                        b = a[:i]+(a[i]^a[j],)+a[i+1:]
                        if b not in s: s.add(b); x.append(b)
        c = x; o.append(len(x))
    return o
z = esfera(8, 3); print('--- bola de radio 3 en 8 bits', z, sum(z))
