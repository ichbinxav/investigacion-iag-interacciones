"""Prueba con politicas que cambian en cada caso (aprendidas con los anteriores), n fijo."""
import json, math, numpy as np
from functools import lru_cache
from scipy.stats import binom
def pon(**d): s = json.dumps(d, default=float, ensure_ascii=False); print(s, flush=True); open('cierre.jsonl', 'a').write(s + '\n')
kl = lambda a, b: (a * math.log(a / b) if a else 0) + (1 - a) * math.log((1 - a) / (1 - b))
def kbin(n, r, d): k = int(binom.ppf(d, n, r)); return k if binom.cdf(k, n, r) <= d else k - 1
def kch(n, r, d):                                               # mayor k con exp(-n kl(k/n,r)) <= d
    if n * kl(0, r) < math.log(1 / d): return -1
    lo, hi = 0, int(n * r)
    while lo < hi: m = (lo + hi + 1) // 2; lo, hi = (m, hi) if m / n < r and n * kl(m / n, r) >= math.log(1 / d) else (lo, m - 1)
    return lo
# adversario optimo con riesgo medio >= r (el cierre del caso malo), rejilla 1/20
for r20, T, k in ((4, 12, 0), (4, 20, 1), (4, 25, 2), (6, 16, 2), (2, 30, 1), (4, 30, 3)):
    @lru_cache(None)
    def V(t, s, q):
        if s > k: return 0.
        if t == T: return float(q >= r20 * T)
        if q + 20 * (T - t) < r20 * T: return 0.
        return max(x / 20 * V(t + 1, s + 1, q + x) + (1 - x / 20) * V(t + 1, s, q + x) for x in range(0, 21))
    r = r20 / 20; pon(q='adversario, n fijo', r=r, n=T, k=k, peor_caso=V(0, 0, 0), binomial=binom.cdf(k, T, r), chernoff=math.exp(-T * kl(k / T, r)))
for r in (.01, .02):
    for d in (.05, .025):
        for R in (0, r / 4, r / 2):
            o = {}
            for nom, f in (('binomial', kbin), ('chernoff', kch)):
                n = 50
                while True:
                    k = f(n, r, d)
                    if k >= 0 and binom.cdf(k, n, R) >= .8: break
                    n += 1
                o[nom] = n
            pon(q='casos de prueba, potencia 0,8', r=r, d=d, R=R, **o)
