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
def formula(v):
    """v = filas proyectadas con la pareja (0,1) primero; meta (1,2,0..0)"""
    return None
for n in (3, 4):
    D, _ = bfs(n); d, e = proy(n); S = Counter(); m = len(D); g = {k: 0 for k in ('rango', 'filas', 'filas/columnas', 'pares', 'pares y traspuesta')}
    for a, dist in D.items():
        am = [a[i] ^ (1 << i) for i in range(n)]; t = trans(a, n); assert D[t] == dist
        h = dict(rango=rango(am), filas=filas(a, n)); h['filas/columnas'] = max(h['filas'], filas(t, n)); h['pares'] = h_pares(a, n, d)
        h['pares y traspuesta'] = max(h['pares'], h_pares(t, n, d), h['filas/columnas'])
        assert h['rango'] <= h['filas'] and max(h.values()) <= dist
        for k in g: g[k] += h[k]
        S['rango = filas'] += h['rango'] == h['filas']; S['pares > filas/columnas'] += h['pares'] > h['filas/columnas']; S['cota exacta (mejor)'] += h['pares y traspuesta'] == dist
    print(f'GL({n},2): estados proyectados {len(d)}, distancia media {sum(D.values())/m:.3f}; medias de las cotas', {k: round(v/m, 3) for k, v in g.items()}, {k: f'{v}/{m}' for k, v in S.items()})
def azar(n, r):
    while True:
        a = tuple(r.getrandbits(n) for _ in range(n))
        if rango(a) == n: return a
r = random.Random(104)
for n in (5, 6, 8):
    d, e = proy(n); M = 2000 if n < 8 else 1000; A = [azar(n, r) for _ in range(M)]
    # exceso de la tabla sobre las filas distintas dentro de la pareja
    ex = Counter(v-sum(x != y for x, y in zip(s, (1, 2)+(0,)*(n-2))) for s, v in d.items())
    mej = mejc = 0
    for a in A:
        f = filas(a, n); c = max(f, filas(trans(a, n), n)); p = h_pares(a, n, d); mej += p > f; mejc += p > c
    print(f'{n} bits: tabla de una pareja {len(d)} estados, {e} transiciones (x{n*(n-1)//2} parejas = {len(d)*n*(n-1)//2}); distancia proyectada - filas distintas:', dict(ex), f'; al azar mejora a filas en {100*mej/M:.1f} % y a filas/columnas en {100*mejc/M:.1f} % (documento 155/600 = 25,8 %)', flush=True)
