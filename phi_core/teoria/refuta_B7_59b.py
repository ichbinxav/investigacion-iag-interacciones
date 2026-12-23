"""59, T2: la cota 2s con lam=1/2 NO se alcanza para s>=2: tras un paso el numerador 2(r-su) es par, asi que solo el propio c puede ser impar."""
from math import gcd
for s in range(1, 40):
    best = 0
    for r in range(1, 2*s):
        if gcd(r, s) > 1: continue
        S = {r}; f = [r]
        while f:
            q = [z for y in f for u in (0, 1) for z in [2*(y - s*u)] if 0 < z < 2*s and z not in S]; q = list(set(q)); S |= set(q); f = q
        best = max(best, len(S) + 1)
    assert best <= s + 1; print(s, 'max estados', best, '| 2s =', 2*s, '| s+1 =', s + 1)
