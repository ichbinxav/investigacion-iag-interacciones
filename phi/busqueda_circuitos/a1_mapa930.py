"""PHI-11..20 y 41-42. ¿Que es el mapa de 930 estados? Hipotesis: transformaciones
afines x->ax+b modulo 31 (31*30=930) con x+1, 2x, 3x y las macros 9x, 4x, 2x+2.
Comprueba tambien que otras lecturas dan 930, 2.790 y 5.580."""
from collections import deque, Counter
from math import sqrt
import json

def comp(g, f, p):            # aplicar f y luego g (g despues de f)
    return (g[0]*f[0] % p, (g[0]*f[1]+g[1]) % p)

def bfs(ops, p):
    d = {(1, 0): 0}; q = deque([(1, 0)]); expans = 0
    while q:
        s = q.popleft()
        for g in ops:
            expans += 1
            t = comp(g, s, p)
            if t not in d: d[t] = d[s]+1; q.append(t)
    return d, expans

PRIM = [(1, 1), (2, 0), (3, 0)]; MAC = [(9, 0), (4, 0), (2, 2)]
out = {}
for p in (31,):
    d3, e3 = bfs(PRIM, p); d6, e6 = bfs(PRIM+MAC, p)
    n = len(d3)
    m3 = sum(d3.values())/n; m6 = sum(d6.values())/n
    s3 = sqrt(sum((v-m3)**2 for v in d3.values())/n); s6 = sqrt(sum((v-m6)**2 for v in d6.values())/n)
    out[p] = dict(estados=n, exp3=e3, exp6=e6, media3=m3, media6=m6, sd3=s3, sd6=s6, max3=max(d3.values()), max6=max(d6.values()),
                  ahorro_longitud=1-m6/m3,
                  z_1347=(1347/200-m3)/(s3/sqrt(200)), z_903=(903/200-m6)/(s6/sqrt(200)))
    print(json.dumps(out[p], indent=1))
    # Ahorro exacto por problema: correlacion entre ambas longitudes => error tipico del cociente
    dif = [d3[k]-d6[k] for k in d3]; md = sum(dif)/n; sd = sqrt(sum((v-md)**2 for v in dif)/n)
    print('ahorro medio por problema', md, 'sd', sd, ' documento:', (1347-903)/200, ' z=', ((1347-903)/200-md)/(sd/sqrt(200)))
# Otros primos: cual da medias compatibles
def primos(n): return [k for k in range(5, n) if all(k % j for j in range(2, int(k**.5)+1))]
for p in primos(60):
    d3, e3 = bfs(PRIM, p); d6, e6 = bfs(PRIM+MAC, p)
    if len(d3) in (930,) or p in (29, 31, 37, 41, 43):
        n = len(d3); print(p, n, e3, e6, round(sum(d3.values())/n, 3), round(sum(d6.values())/n, 3))
print('porcentajes del documento: 1347->903 =', round(100*(1-903/1347), 2), '% ; citado aparte 34,11 %')
# Que fracciones a/b pequenas dan 34,11 % y 104,38 %
def frac(x, dec, lim):
    return [(a, b) for b in range(1, lim) for a in [round(x*b/100)] if round(100*a/b, dec) == x]
print('34,11% denominadores minimos', frac(34.11, 2, 700)[:8]); print('104,38%', frac(104.38, 2, 700)[:8])
