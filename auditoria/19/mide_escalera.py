"""Primer m con cota <= objetivo, original y conjunto, para cada techo K; LIX; radios con signos mezclados."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cota_conjunta import *
from cota_conjunta import _termino
def lix(m, niv):   # soporte de cardinalidad minima: 1<=t<=s, 0<=w<=t
    def una(s):
        o = F(0)
        for t in range(1, s + 1):
            for w in range(t + 1):
                o += C(m, 8) * C(s, t) * C(256 - s, w) * min(_termino(m, t + b, s - t + w - b, niv(b, s - t + w - b), b) for b in range(w + 1))
        return o
    return max(una(s) for s in range(1, 16))
if sys.argv[1] == 'signos':
    import random; random.seed(19); mal = 0
    for _ in range(600):
        b = random.randint(1, 4); L = random.randint(2, 3)
        D = F((b + 1) ** 2 // 4, b + 1); e = 40 * D / (b * (L - 1) + 2 * D); H = (40 - 2 * e) / (L - 1)
        x = [random.choice([-1, 1]) * random.choice([80, 120, 80 + F(random.randint(0, 40)), 80 + e + H / 2]) for _ in range(b)]
        g = [[(1 if v > 0 else -1) * (80 + e + i * H) for i in range(L)] for v in x]
        best = min(max(sum(max(z - y, 0) for z, y in zip(c, x)), sum(max(y - z, 0) for z, y in zip(c, x))) for c in itertools.product(*g))
        mal += best > radio(b, L)
    print('signos mezclados: 600 casos, violaciones', mal)
if sys.argv[1] == 'lix':
    for m in (78, 77, 76, 75, 74): print('LIX', m, *['%.6g' % float(lix(m, f)) for f in (niveles_original, niveles_conjunto)], flush=True)
if sys.argv[1] == 'K':
    for K in map(int, sys.argv[2:]):
        for nom, f in (('original', niveles_original), ('conjunto', niveles_conjunto)):
            m = 74
            while True:
                v = peor(m, K, f)[0]
                if v <= F(36, 100000): break       # hueco que deja la etapa de 100
                m += 1
            print('K', K, nom, 'primer m con cota<=0,00036:', m, '%.3g' % float(v), flush=True)
