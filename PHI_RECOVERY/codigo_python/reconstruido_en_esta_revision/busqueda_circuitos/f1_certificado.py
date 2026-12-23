"""Pieza util: solucion rapida (mejor Gauss) + cota inferior barata (filas distintas + tabla de
106 casos, en A y su traspuesta). Si coinciden, el optimo queda CERTIFICADO sin buscar; si no,
el agente sabe que no puede afirmarlo. Exacto en GL(4,2); en 8 bits, palabras cortas y azar."""
import sys, random
from itertools import permutations
from time import process_time as C
sys.path.insert(0, sys.argv[1])
from b1_gauss import bfs, trans
from b6_cotas_lib import proy, rango
from d1_sintesis import gauss_mejor
mini = {}
def clave(v):
    m = 0
    for x in v[2:]: m |= 1 << x
    return v[0], v[1], m >> 1
def filas(v): return (v[0] != 1)+(v[1] != 2)+sum(x != 0 for x in v[2:])
for v, k in proy(5)[0].items(): mini[clave(v)] = k-filas(v)
def cota(a, n):
    best = 0
    for z in (a, trans(a, n)):
        for c1 in range(n):
            for c2 in range(c1+1, n):
                w = [(x >> c1 & 1) | (x >> c2 & 1) << 1 for x in z]; v = (w[c1], w[c2])+tuple(w[k] for k in range(n) if k != c1 and k != c2)
                best = max(best, filas(v)+mini[clave(v)])
        best = max(best, sum(z[i] != 1 << i for i in range(n)))
    return best
D, _ = bfs(4); M = random.Random(4).sample(list(D), 2500); O = list(permutations(range(4)))
t = C(); s = [(gauss_mejor(a, 4, O), cota(a, 4), D[a]) for a in M]; t = C()-t
assert all(l <= d <= u for u, l, d in s)
print(f'GL(4,2), {len(M)} matrices: certificadas {sum(u == l for u, l, _ in s)}, optimas de verdad {sum(u == d for u, _, d in s)}, certificadas en falso {sum(u == l != d for u, l, d in s)}; {1e6*t/len(M):.0f} us cada una')
n = 8; r = random.Random(108); O = [tuple(range(n)), tuple(range(n))[::-1]]+[tuple(r.sample(range(n), n)) for _ in range(6)]
for L in (3, 4, 5, 6, 8, 10, 0):
    ob = []
    while len(ob) < 100:
        if L:
            a = [1 << i for i in range(n)]
            for _ in range(L): i, j = r.sample(range(n), 2); a[i] ^= a[j]
        else:
            a = [r.getrandbits(n) for _ in range(n)]
            if rango(a) < n: continue
        ob.append(tuple(a))
    t = C(); s = [(gauss_mejor(a, n, O), cota(a, n)) for a in ob]; t = C()-t
    print(f'8 bits, {"palabras de "+str(L) if L else "al azar"}: certificadas {sum(u == l for u, l in s)}/100, hueco medio {sum(u-l for u, l in s)/100:.2f} puertas; {1000*t/100:.2f} ms cada una')
