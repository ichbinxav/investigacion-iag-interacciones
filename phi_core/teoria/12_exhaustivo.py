"""Comprobaciones exhaustivas de los teoremas de 12.md. Fracciones exactas salvo los umbrales."""
import itertools, math
from fractions import Fraction as F
# T1: existe G con f=G(h) <=> no hay gemelos culpables. Todas las f:{0..7}->{0,1} y todas las h:{0..7}->{0,1,2}
mal = tot = 0
for h in itertools.product(range(3), repeat=8):
    if any(h[i] > max(h[:i], default=-1) + 1 for i in range(8)): continue      # h salvo renombrar valores
    m = [sum(1 << i for i in range(8) if h[i] == v) for v in range(3)]
    G = {sum(m[v] for v in range(3) if g >> v & 1) for g in range(8)}           # todas las G posibles, una a una
    for f in range(256):
        culp = any(h[i] == h[j] and (f >> i & 1) != (f >> j & 1) for i in range(8) for j in range(i))
        mal += (f in G) == culp; tot += 1
print('T1 casos', tot, 'fallos', mal)
# T2: trios distintos en una fibra finita, salida binaria: P(ver diferencia) = 3/2 rho, todas las fibras de talla 3..12
mal = tot = 0; lo = F(9); hi = F(0)
for M in range(3, 13):
    for a in range(M + 1):
        rho = F(2 * a * (M - a), M * (M - 1)); det = 1 - F(math.comb(a, 3) + math.comb(M - a, 3), math.comb(M, 3)); mal += det != F(3, 2) * rho; tot += 1
print('T2 binario casos', tot, 'fallos', mal)
mal = tot = 0
for M in range(3, 10):                                                         # salida de cualquier tamano: rho <= det <= 3/2 rho
    def part(n, k):
        if n == 0: yield (); return
        for i in range(min(n, k), 0, -1):
            for r in part(n - i, i): yield (i,) + r
    for p in part(M, M):
        rho = 1 - F(sum(c * (c - 1) for c in p), M * (M - 1)); det = 1 - F(sum(math.comb(c, 3) for c in p), math.comb(M, 3)); tot += 1; mal += not rho <= det <= F(3, 2) * rho
print('T2 general casos', tot, 'fallos', mal)
# T3: grupos de r contra el peor mundo. Rival del teorema: fraccion 2rho de fibras mitad y mitad. Umbral donde r iguala a 3
fi = lambda r, x: -math.log(1 - 2 * x * (1 - 2. ** (1 - r))) / r
for r in range(4, 13):
    a, b = 1e-6, .5
    if fi(3, b) >= fi(r, b): print('T3 r', r, 'nunca supera a 3'); continue
    for _ in range(80):
        c = (a + b) / 2
        if fi(3, c) >= fi(r, c): a = c
        else: b = c
    print('T3 r', r, 'umbral rho', round(a, 4))
mal = sum(fi(3, i / 4000) < fi(r, i / 4000) - 1e-15 for r in (1, 2, *range(4, 200)) for i in range(1, 1001)); print('T3 rejilla rho<=1/4 fallos', mal)
# el peor mundo: det_r es concava en rho de la fibra -> el minimo esta en mezclar fibras puras con fibras mitad y mitad
mal = 0
for r in range(2, 12):
    v = [(2 * p * (1 - p), 1 - p ** r - (1 - p) ** r) for p in (F(i, 60) for i in range(31))]
    mal += sum(d < 2 * x * (1 - F(1, 2 ** (r - 1))) for x, d in v)
print('T3 cuerda fallos', mal)
# T4: bajada. Todas las f de 4 bits, todos los pares culpables: arista correcta en <= techo(log2 d) preguntas
def baja(f, x, y):
    n = 0; D = [i for i in range(4) if (x ^ y) >> i & 1]
    while len(D) > 1:
        z = x
        for i in D[:len(D) // 2]: z ^= 1 << i
        n += 1
        if f >> z & 1 != f >> x & 1: y = z; D = D[:len(D) // 2]
        else: x = z; D = D[len(D) // 2:]
    return D[0], x, n
mal = tot = 0
for f in range(1 << 16):
    if f % 7: continue                                                         # una de cada 7 funciones
    for x in range(16):
        for y in range(x):
            if (f >> x ^ f >> y) & 1:
                i, z, n = baja(f, x, y); tot += 1; mal += n > math.ceil(math.log2(bin(x ^ y).count('1'))) or not (f >> z ^ f >> (z ^ 1 << i)) & 1
print('T4 pares', tot, 'fallos', mal)
