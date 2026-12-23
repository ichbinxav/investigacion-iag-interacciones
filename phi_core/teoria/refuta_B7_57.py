"""57: T7 y T4. El umbral de T4 supone que se escriben las cadenas repetidas; si la busqueda quita conductas repetidas, basta una biblioteca menor."""
from itertools import product
n = 7; g = [tuple(range(1, n)) + (0,), (1, 0) + tuple(range(2, n))]; e = tuple(range(n))
def capas(G):
    d = {e: 0}; f = [e]; L = 0; tam = [1]
    while f:
        L += 1; q = []
        for p in f:
            for s in G:
                r = tuple(s[i] for i in p)
                if r not in d: d[r] = L; q.append(r)
        f = q; tam.append(len(q))
    return d, tam
d, tam = capas(g); print('capas', tam, 'novedad>=8:', sum(v >= 8 for v in d.values()), '(identidad fuera)', len(d))
print('busqueda sin repetidos: conductas de novedad 2..k y umbral b^2+..+b^k', [(k, sum(tam[2:k+1]), sum(2**j for j in range(2, k+1))) for k in range(2, 11)])
