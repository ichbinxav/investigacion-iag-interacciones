"""PHI-95..98. Que eliminacion de Gauss gasta 812 XOR en las 168 matrices de GL(3,2)
y cuanto gastan las demas. Matriz = tupla de filas (enteros). Todo exacto (sin azar)."""
from collections import deque
from itertools import product, permutations
import sys, json

def bfs(n):
    root = tuple(1 << i for i in range(n)); d = {root: 0}; q = deque([root]); e = 0
    ops = [(i, j) for i in range(n) for j in range(n) if i != j]
    while q:
        a = q.popleft()
        for i, j in ops:
            e += 1; b = list(a); b[i] ^= b[j]; b = tuple(b)
            if b not in d: d[b] = d[a]+1; q.append(b)
    return d, e

def trans(a, n): return tuple(sum(((a[i] >> j) & 1) << i for i in range(n)) for j in range(n))
def inversa(a, n):
    a = list(a); b = [1 << i for i in range(n)]
    for c in range(n):
        k = next(i for i in range(c, n) if a[i] >> c & 1); a[c], a[k] = a[k], a[c]; b[c], b[k] = b[k], b[c]
        for i in range(n):
            if i != c and a[i] >> c & 1: a[i] ^= a[c]; b[i] ^= b[c]
    return tuple(b)

def gauss(a, n, pivote, cual, forma, orden, ambos=False):
    """pivote: 'swap3' (intercambio = 3 XOR), 'swap3+' (1 XOR si basta), 'suma' (sumar una fila = 1 XOR),
    'swap2' (dos XOR: fila c += k, k += c), 'gratis' (renombrar cables).  cual: primera/ultima/ligera fila util.
    forma: 'jordan' (limpia arriba y abajo) o 'dos' (baja y luego sube)."""
    a = list(a); x = 0
    for t, c in enumerate(orden):
        rest = [i for i in orden[t:]]
        if not a[c] >> c & 1:
            cand = [i for i in rest if i != c and a[i] >> c & 1]
            k = cand[0] if cual == 'primera' else cand[-1] if cual == 'ultima' else min(cand, key=lambda i: bin(a[i]).count('1'))
            if pivote == 'swap3': a[c], a[k] = a[k], a[c]; x += 3
            elif pivote == 'gratis': a[c], a[k] = a[k], a[c]
            elif pivote == 'suma': a[c] ^= a[k]; x += 1
            elif pivote == 'swap2': a[c] ^= a[k]; a[k] ^= a[c]; x += 2
        lim = [i for i in orden if i != c] if forma == 'jordan' else [i for i in orden[t+1:]]
        for i in lim:
            if a[i] >> c & 1: a[i] ^= a[c]; x += 1
    if forma == 'dos':
        for t in range(n-1, -1, -1):
            c = orden[t]
            for i in orden[:t]:
                if a[i] >> c & 1: a[i] ^= a[c]; x += 1
    assert a == [1 << i for i in range(n)]
    return x

def tabla(n):
    d, e = bfs(n); base = tuple(range(n)); res = {}
    for pv, cu, fo in product(('swap3', 'swap2', 'suma', 'gratis'), ('primera', 'ultima', 'ligera'), ('jordan', 'dos')):
        res[(pv, cu, fo)] = sum(gauss(a, n, pv, cu, fo, base) for a in d)
    return d, e, res

if __name__ == '__main__':
    for n in (3, 4):
        d, e, res = tabla(n); opt = sum(d.values())
        hist = [list(d.values()).count(k) for k in range(max(d.values())+1)]
        print(f'GL({n},2): {len(d)} matrices, transiciones {e}, optimo total {opt}, media {opt/len(d):.4f}, max {max(d.values())}, por distancia {hist}')
        for k, v in sorted(res.items(), key=lambda z: z[1]): print('  ', *k, v, f'{v/len(d):.3f}', '<<< 812' if v == 812 else '')
