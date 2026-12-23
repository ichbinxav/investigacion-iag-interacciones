"""PHI-11..20: ¿dan -34,11 % y +104,38 % A LA VEZ alguna semilla corriente? Mod 31, busqueda que
para al SACAR el objetivo de la cola (la cuenta confirmada en PHI-21). Y de paso 1.347/903."""
import sys, random, numpy as np
sys.path.insert(0, sys.argv[1])
from a11_lib import orden, P3, M
p = 31; A = orden(P3, p); B = orden(P3+M, p); d3, e3, d6, e6 = A[0], A[2], B[0], B[2]
est = np.nonzero(d3 >= 0)[0]; L3 = est[np.argsort(e3[est])]; L6 = est[np.argsort(e6[est])]
r = random.Random(0); Z = []
for _ in range(4000):
    t = np.array([L3[r.randrange(930)] for _ in range(100)]); Z.append((100*(1-d6[t].sum()/d3[t].sum()), 100*(e6[t].sum()/e3[t].sum()-1)))
Z = np.array(Z); print('100 objetivos: 2,5/50/97,5 %', np.percentile(Z, [2.5, 50, 97.5], axis=0).round(2).tolist())
n = 0; hit = []
def prueba(nom, t):
    global n
    t = np.asarray(t)
    c3 = np.cumsum(d3[t]); c6 = np.cumsum(d6[t]); x3 = np.cumsum(e3[t]); x6 = np.cumsum(e6[t])
    for N in (20, 30, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300, 400, 500):
        if N > len(t): break
        n += 1; a = 100*(1-c6[N-1]/c3[N-1]); b = 100*(x6[N-1]/x3[N-1]-1)
        if abs(a-34.11) < .0051 and abs(b-104.38) < .0051: print('DOBLE', nom, N, a, b)
        if (c3[N-1], c6[N-1]) == (1347, 903): print('1347/903', nom, N)
for s in list(range(0, 61))+[99, 100, 123, 1234, 2024, 2025, 2026]:
    for nl, l in (('bfs3', L3), ('bfs6', L6), ('ab', est), ('bfs3 sin id', L3[1:]), ('ab sin id', est[est != p])):
        r = random.Random(s); prueba((s, nl, 'choice'), [l[r.randrange(len(l))] for _ in range(500)])
        g = np.random.default_rng(s); prueba((s, nl, 'np'), l[g.integers(0, len(l), 500)])
    r = random.Random(s); prueba((s, 'randrange a,b'), [r.randrange(1, p)*p+r.randrange(p) for _ in range(500)])
    for L in range(4, 21):
        r = random.Random(s); t = []
        for _ in range(500):
            a, b = 1, 0
            for _ in range(L): ga, gb = P3[r.randrange(3)]; a, b = ga*a % p, (ga*b+gb) % p
            t.append(a*p+b)
        prueba((s, 'palabra', L), t)
print('pruebas', n)
