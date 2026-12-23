"""52, T4b: en arbol de mitades, testigos medios por pregunta <= entropia de las respuestas. Todas las columnas de n leyes con k respuestas, todos los arboles de mitades."""
from functools import lru_cache
from math import log2
import itertools as I
@lru_cache(None)
def f(c):
    if len(c) == 1: return 0
    b = 0
    for A in set(I.combinations(c, len(c) // 2)):
        B = list(c)
        for a in A: B.remove(a)
        b = max(b, f(A) + f(tuple(B)) + sum(x not in B for x in A) + sum(x not in A for x in B))
    return b
def H(c): return -sum(c.count(v) / len(c) * log2(c.count(v) / len(c)) for v in set(c))
for k in (2, 3, 4, 5):
    for n in (2, 4, 8):
        C = list(I.combinations_with_replacement(range(k), n)); mal = sum(f(c) / n > H(c) + 1e-9 for c in C); print('respuestas', k, 'leyes', n, 'columnas', len(C), 'fallos', mal, 'maximo', max(f(c) / n for c in C), 'log2 k', round(log2(k), 3))
