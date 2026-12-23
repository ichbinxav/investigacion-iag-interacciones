"""PHI-49 (600 problemas): B=19.188=3*6396, C=38.376=6*6396, D=25.584=4*6396.
¿Que modulos p suman p(p-1)=6396 estados? Prueba independiente de que el dominio es el
grupo afin con x+1, 2x, 3x y las tres macros."""
from itertools import combinations
from math import sqrt
import sys
sys.argv = ['x']
from collections import deque
def bfs(ops, p):
    d = {(1, 0): 0}; q = deque([(1, 0)])
    while q:
        a, b = q.popleft()
        for ga, gb in ops:
            t = (ga*a % p, (ga*b+gb) % p)
            if t not in d: d[t] = d[(a, b)]+1; q.append(t)
    return d
print(19188/3, 38376/6, 25584/4)
PR = [q for q in range(5, 83) if all(q % j for j in range(2, int(q**.5)+1))]
for k in (1, 2, 3, 4):
    for c in combinations(PR, k):
        if sum(q*(q-1) for q in c) == 6396: print('modulos con 6396 estados:', c)
P3 = [(1, 1), (2, 0), (3, 0)]; M = [(9, 0), (4, 0), (2, 2)]
for c in ((31, 43, 61),):
    m = v = m6 = v6 = e = ve = 0
    for q in c:
        d = bfs(P3, q); d6 = bfs(P3+M, q); n = len(d); x = [d[t] for t in d]; y = [d6[t] for t in d]
        mu = sum(x)/n; m += 200*mu; v += 200*sum((i-mu)**2 for i in x)/n; mu = sum(y)/n; m6 += 200*mu; v6 += 200*sum((i-mu)**2 for i in y)/n
        e += 200*3*(n-1)/2; ve += 200*9*(n*n-1)/12
        for nom, extra in (('9x', (9, 0)), ('4x', (4, 0)), ('2x+2', (2, 2))): print('  p', q, n, 'media con solo', nom, round(sum(bfs(P3+[extra], q).values())/n, 3))
    print(c, 'esperado: instrucciones', round(m), '+-', round(sqrt(v)), '(4.838, 4.824) ; macros', round(m6), '+-', round(sqrt(v6)), '(3.083, 3.072) ; expansiones desde cero', round(e), '+-', round(sqrt(ve)), '(1.934.913)')
