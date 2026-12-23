"""PHI-102..103, rival fuerte: la tabla COMPLETA de GL(5,2) (9.999.360 matrices), 1 byte por
clave de 25 bits. Una vez hecha, cualquier circuito de 5 bits sale optimo leyendo."""
import numpy as np, numba as nb, random, sys, statistics as st
from time import perf_counter as T, process_time as C
@nb.njit(cache=False)
def completa(n, dist, cola):
    N = n*n; m = (1 << n)-1; root = 0
    for i in range(n): root |= 1 << (i*n+i)
    dist[:] = 255; dist[root] = 0; cola[0] = root; a = 0; b = 1; tr = 0
    while a < b:
        s = cola[a]; a += 1; k = dist[s]+1
        for j in range(n):
            f = (s >> (j*n)) & m
            for i in range(n):
                if i != j:
                    t = s ^ (f << (i*n)); tr += 1
                    if dist[t] == 255: dist[t] = k; cola[b] = t; b += 1
    return b, tr
@nb.njit(cache=False)
def circuito(n, dist, s, sal):
    m = (1 << n)-1; k = dist[s]; q = 0
    while k:
        for j in range(n):
            f = (s >> (j*n)) & m; ok = False
            for i in range(n):
                if i != j and dist[s ^ (f << (i*n))] == k-1:
                    s ^= f << (i*n); sal[q] = i*n+j; q += 1; ok = True; break
            if ok: break
        k -= 1
    return q
t = C(); d4 = np.empty(1 << 16, np.uint8); c4 = np.empty(20160, np.uint32); completa(4, d4, c4); print(f'compilar: {C()-t:.2f} s CPU')
t = C()
for _ in range(50): b4, tr4 = completa(4, d4, c4)
print(f'GL(4,2): {b4} estados, {tr4} transiciones, {1000*(C()-t)/50:.3f} ms CPU por tabla completa')
d5 = np.empty(1 << 25, np.uint8); c5 = np.empty(9999360, np.uint32); v = []
for _ in range(2): t = C(); w = T(); b5, tr5 = completa(5, d5, c5); v.append((C()-t, T()-w))
print(f'GL(5,2): {b5} estados, {tr5} transiciones, CPU {min(x[0] for x in v):.2f} s, reloj {min(x[1] for x in v):.2f} s; tabla 33,6 MB')
h = np.bincount(d5[c5]); print('por distancia', h.tolist(), 'media', round(float((h*np.arange(len(h))).sum()/b5), 4))
r = random.Random(102); obj = [int(c5[r.randrange(b5)]) for _ in range(20000)]; sal = np.zeros(32, np.int64); circuito(5, d5, obj[0], sal)
t = C(); L = []
for s in obj:
    q = circuito(5, d5, s, sal); L.append(q)
t = C()-t; print(f'extraer circuito completo: {1e6*t/len(obj):.2f} us cada uno; media de puertas {st.mean(L):.3f}')
bad = 0
for s in obj[:2000]:
    q = circuito(5, d5, s, sal); x = s
    for g in sal[:q]: i, j = divmod(int(g), 5); x ^= ((x >> (j*5)) & 31) << (i*5)
    bad += x != sum(1 << (i*6) for i in range(5)) or q != d5[s]
print('circuitos comprobados 2000, malos', bad)
