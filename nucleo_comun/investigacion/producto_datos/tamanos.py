"""NO EJECUTADO (no llegó el turno): ninguna cifra del informe sale de aquí. Tamaños de examen y sesgo al barajar votos. Sin datos reales."""
import json, math
from functools import lru_cache
from fractions import Fraction as Fr
def cdf(k, n, p):                                  # P(Bin(n,p) <= k), con logaritmos
    return math.fsum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)+i*math.log(p)+(n-i)*math.log1p(-p)) for i in range(k+1)) if k >= 0 else 0.0
def tope(n, r, d):                                 # más fallos aceptables: P(Bin(n,r)<=k) <= d
    k = -1
    while cdf(k+1, n, r) <= d: k += 1
    return k
out = dict(riesgo=[], sesgo=[])
for r in (.01, .02, .05):
    for fr in (.25, .5, .7):
        for d in (.05,):
            n = int(3/r)
            while True:                            # primer n (rejilla del 2 %) desde el que la potencia es >= 0,9 en 3 puntos seguidos
                if all(cdf(tope(m, r, d), m, r*fr) >= .9 for m in (n, int(n*1.02)+1, int(n*1.04)+2)): break
                n = int(n*1.02)+1
            out['riesgo'].append(dict(promesa=r, riesgo_real=r*fr, casos=n, fallos_admitidos=tope(n, r, d)))
def sesgo(m, p, tope_n):
    """Dos clases, voto A con prob. p, se retira al llegar a m iguales (o a tope_n). P(primer voto = ganador final): en orden real y barajando."""
    p = Fr(p); real = bar = panel = Fr(0); N = 2*m-1
    @lru_cache(None)
    def rec(a, b): return {(a, b): Fr(1)} if max(a, b) == m else mezcla(a, b)
    def mezcla(a, b):
        o = {}
        for q, s in ((p, rec(a+1, b)), (1-p, rec(a, b+1))):
            for k, v in s.items(): o[k] = o.get(k, 0)+q*v
        return o
    for q, ini, gana in ((p, (1, 0), 0), (1-p, (0, 1), 1)):
        for (a, b), v in rec(*ini).items(): real += q*v*((a > b) == (gana == 0))
    for (a, b), v in mezcla(0, 0).items(): bar += v*Fr(max(a, b), a+b)
    return float(real), float(bar)
for m in (2, 3, 5, 10):
    for p in ('1/2', '3/5', '7/10', '9/10'):
        a, b = sesgo(m, p, 25); out['sesgo'].append(dict(iguales=m, p=p, primer_voto_orden_real=round(a, 4), barajado=round(b, 4)))
json.dump(out, open('tamanos.json', 'w'), indent=1); print(json.dumps(out))
