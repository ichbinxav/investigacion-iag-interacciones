"""PHI-95..107. ¿Que valen las cotas? Exacto en GL(3,2) y GL(4,2): admisibilidad de rango,
filas y proyecciones; quien domina a quien; hueco medio con la distancia real.
Despues, en 6 y 8 bits al azar, cuantas veces una proyeccion mejora la cota gratuita."""
import sys, random
from collections import deque, Counter
sys.path.insert(0, sys.argv[1])
from b1_gauss import bfs, trans
def rango(f):
    b = []
    for x in f:
        for y in b: x = min(x, x ^ y)
        if x: b.append(x)
    return len(b)
def filas(a, n): return sum(a[i] != 1 << i for i in range(n))
def proy(n):
    """UNA tabla para las columnas (0,1); las demas parejas salen renombrando cables"""
    r = tuple(((1 << i) & 3) for i in range(n)); r = (1, 2)+(0,)*(n-2); d = {r: 0}; q = deque([r]); e = 0
    while q:
        a = q.popleft()
        for i in range(n):
            for j in range(n):
                if i != j:
                    e += 1
                    if a[j]:
                        b = list(a); b[i] ^= b[j]; b = tuple(b)
                        if b not in d: d[b] = d[a]+1; q.append(b)
    return d, e
def h_par(a, n, d, c1, c2):
    v = [(x >> c1 & 1) | (x >> c2 & 1) << 1 for x in a]
    return d[(v[c1], v[c2])+tuple(v[k] for k in range(n) if k != c1 and k != c2)]
def h_pares(a, n, d): return max(h_par(a, n, d, c1, c2) for c1 in range(n) for c2 in range(c1+1, n))
