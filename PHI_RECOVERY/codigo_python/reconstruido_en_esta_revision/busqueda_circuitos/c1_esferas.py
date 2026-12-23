"""Tamano exacto de las esferas (matrices a distancia k de la identidad) en GL(n,2).
PHI-108..110: 'mapa de 52.277 estados' en ocho bits. ¿Es una bola entera?"""
import numpy as np
from time import perf_counter as T
def bola(n, R, tope=3_000_000):
    root = sum(1 << (i*n+i) for i in range(n)); m = (1 << n)-1
    fr = np.array([root], np.uint64); prev = np.array([], np.uint64); tam = [1]
    for k in range(1, R+1):
        partes = []
        for i in range(n):
            for j in range(n):
                if i != j: partes.append(fr ^ (((fr >> np.uint64(j*n)) & np.uint64(m)) << np.uint64(i*n)))
        x = np.unique(np.concatenate(partes)); x = x[~np.isin(x, fr, assume_unique=True)]; x = x[~np.isin(x, prev, assume_unique=True)]
        prev, fr = fr, x; tam.append(len(x))
        if len(x)*n*(n-1) > tope*10: break
    return tam
for n, R in ((3, 6), (4, 9), (5, 5), (6, 4), (7, 4), (8, 3)):
    t = T(); s = bola(n, R); print(n, 'esferas', s, 'acumulado', np.cumsum(s).tolist(), f'{T()-t:.2f}s')
