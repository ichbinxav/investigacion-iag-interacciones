"""El suelo por recuentos frente a otra cuenta: recorre TODAS las historias ordenadas (sin usar recuentos), con fracciones exactas."""
import numpy as np, random, techo as K
from fractions import Fraction as Q
def hist(P, T, lam, libre):
    k = len(P[0]); g = [[x == max(p) for x in p] for p in P]
    def val(c, W, t):                              # W[i] = masa del caso i tras esta historia
        if t == T: return T * sum(W)
        f = [sum(w for w, gi in zip(W, g) if not gi[j]) for j in range(k)]; fa = min(f) if libre else f[c.index(max(c))]
        s = Q(0)
        for j in range(k):
            W2 = [w * Q(p[j] - c[j], sum(p) - t) for w, p in zip(W, P)]
            if any(W2): s += val(c[:j] + (c[j] + 1,) + c[j + 1:], W2, t + 1)
        return min(t * sum(W) + lam * fa, s)
    return val((0,) * k, [Q(1, len(P))] * len(P), 0)
random.seed(1); peor = 0; n = 0
for _ in range(60):
    k = random.choice((2, 3)); T = random.choice((2, 3, 4)); P = []
    while len(P) < 4:
        p = [random.randint(0, 5) for _ in range(k)]
        if sum(p) >= T: P.append(p)
    for lam in (1, 3, 10, 50):
        for lib in (False, True): peor = max(peor, abs(float(hist(P, T, lam, lib)) - K.simetrico(np.array(P), T, np.array([float(lam)]), lib)[0])); n += 1
print('casos', n, 'diferencia maxima', peor)
