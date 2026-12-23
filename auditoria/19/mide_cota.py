import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cota_conjunta import *
# 1) radio: fuerza bruta en rejilla fina frente a la formula
mal = 0; n = 0
for b in (1, 2, 3):
    for L in (2, 3, 4):
        D = F((b + 1) ** 2 // 4, b + 1); e = 40 * D / (b * (L - 1) + 2 * D); H = (40 - 2 * e) / (L - 1)
        niv = [80 + e + i * H for i in range(L)]
        pts = [80 + F(40 * i, 24) for i in range(25)]; top = F(0)
        for x in itertools.combinations_with_replacement(pts, b):
            best = min(max(sum(max(z - y, 0) for z, y in zip(c, x)), sum(max(y - z, 0) for z, y in zip(c, x)))
                       for c in itertools.product(niv, repeat=b))
            top = max(top, best); n += 1
        mal += top > radio(b, L)
        print('radio b', b, 'L', L, 'fuerza bruta', round(float(top), 3), '<= cota', round(float(radio(b, L)), 3), 'independiente', round(20 * b / L, 3))
print('casos', n, 'violaciones', mal)
print('m K  original  conjunto  razon')
for m, K in [(56, 1), (78, 9), (78, 10), (77, 9), (76, 9), (75, 9), (74, 9), (80, 10), (79, 10)]:
    a, b = peor(m, K, niveles_original), peor(m, K, niveles_conjunto)
    print(m, K, '%.6g s=%d' % (a[0], a[1]), '%.6g s=%d' % (b[0], b[1]), round(float(a[0] / b[0]), 2), flush=True)
