"""59 con codigo propio: lam=1/2, maximo de estados 2s; familia de 3 estados; cruce de T5 = submatriz 2x2 prohibida; T4b."""
from fractions import Fraction as F
import random, functools
print = functools.partial(print, flush=True)
def cortes(l, c, tope=40):
    J = 1 / (1 - l); S = {c}; f = [c]
    while f:
        q = []
        for y in f:
            for u in (0, 1):
                z = (y - u) / l
                if 0 < z < J and z not in S: S.add(z); q.append(z)
        f = q
        if len(S) > tope: return None
    return S
for s in range(2, 9):
    m = max(len(cortes(F(1, 2), F(r, s))) + 1 for r in range(1, 2*s) if F(r, s).denominator == s); print('s', s, 'max estados', m, 'cota', 2*s)
fin = [(l, c) for q in range(3, 10) for p in range(q//2 + 1, q) if F(p, q).denominator == q for l in [F(p, q)] for d in range(2, 13) for r in range(1, 5*d) if (c := F(r, d)) < 1/(1-l) and cortes(l, c)]
print('lam racional, c con denominador<=12, q<=9: finitos', len(set(fin)), 'max lam', float(max((l for l, _ in fin), default=0)))
for l in (F(3, 5), F(8, 15), F(11, 18)): print(l, [len(cortes(l, l**k * l / (1 - l*l))) + 1 for k in range(4)])
r = random.Random(1); mal = tot = 0
for l, c, n in ((2/3, 1.3, 256), (.9, 5, 256)):
    d = 1 / (1 - l) / n; e = d / 2 / (1 - l); x = .5; k = round(x / d); m = q = 0
    for _ in range(100000):
        u = r.getrandbits(1); x = l*x + u; k = round((l*k*d + u) / d); q += abs(k*d - c) <= e; m += abs(k*d - c) > e and (k*d >= c) != (x >= c)
    print('aviso', round(l, 2), 'calla', q / 1e5, 'falla', m)
