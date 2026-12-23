"""Comprobaciones exactas: repeticiones, precio de las opiniones, tres testigos."""
import itertools, os, importlib.util
from fractions import Fraction as F
import numpy as np
s = importlib.util.spec_from_file_location('t17', os.path.join(os.path.dirname(os.path.abspath(__file__)), '17_testigos.py')); t = importlib.util.module_from_spec(s); s.loader.exec_module(t)
# T1: potencia maxima (Neyman-Pearson exacto) para decir 'aqui no hay ley' errando <= alfa sobre funciones al azar
mal = casos = 0; al = F(1, 20)
for A, N, n in ((2, 2, 4), (2, 3, 5), (3, 2, 4)):
    for xs in itertools.product(range(N), repeat=n):
        r = n - len(set(xs)); D = {}
        for f in itertools.product(range(A), repeat=N): k = tuple(f[x] for x in xs); D[k] = D.get(k, F(0)) + F(1, A ** N)
        p0 = F(1, A ** n); gasta = al; pot = F(0)
        for q in sorted(D.get(y, F(0)) for y in itertools.product(range(A), repeat=n)):   # primero lo menos creible con ley
            if q == 0: pot += p0
            else: x = min(F(1), gasta / q); pot += p0 * x; gasta -= q * x
        casos += 1; mal += pot != 1 - F(1, A ** r) * (1 - al)
print('T1 secuencias de entradas', casos, 'desacuerdos con la formula', mal)
# T1 adaptativo: todas las estrategias de N=2, A=2, n=3 (entrada segun lo visto), con repeticiones <= r
mal = casos = 0
nod = [h for k in range(3) for h in itertools.product((0, 1), repeat=k)]
for est in itertools.product((0, 1), repeat=len(nod)):
    e = dict(zip(nod, est)); D = {}; R = {}
    for y in itertools.product((0, 1), repeat=3):
        xs = [e[y[:k]] for k in range(3)]; v = {}; ok = all(v.setdefault(x, o) == o for x, o in zip(xs, y)); R[y] = 3 - len(set(xs)); D[y] = F(1, 2 ** len(set(xs))) if ok else F(0)
    gasta = al; pot = F(0)
    for y in sorted(D, key=lambda y: D[y]):
        if D[y] == 0: pot += F(1, 8)
        else: x = min(F(1), gasta / D[y]); pot += F(1, 8) * x; gasta -= D[y] * x
    casos += 1; mal += pot > 1 - F(1, 2 ** max(R.values())) * (1 - al)
print('T1 estrategias adaptativas', casos, 'por encima de la cota', mal)
# T2: potencia media maxima exacta de una regla que entrega una ley. K leyes de N=4 entradas, 2 respuestas
r = np.random.default_rng(0); mal = 0; pega = 0
for _ in range(300):
    K = int(r.integers(2, 9)); L = np.array(list(itertools.product((0, 1), repeat=4)))[r.choice(16, K, replace=False)]; n = int(r.integers(1, 7)); xs = r.integers(0, 4, n)
    c = {}
    for l in L: k = tuple(l[xs]); c[k] = c.get(k, 0) + 1
    # cada dato y tiene 2^-n bajo azar; entregar una ley compatible gana 1/K. Con presupuesto alfa=1/8 caben alfa*2^n datos
    pot = min(F(1, 8) * 2 ** n, len(c)) / K; mal += pot > F(1, 8) * 2 ** n / K; pega += pot == F(1, 8) * 2 ** n / K
print('T2 casos 300, por encima de la cota', mal, ', la alcanzan', pega)
u = np.unique(t.LEY, axis=0); C = []
for x in u:
    if all((x != c).mean() > .4 for c in C): C.append(x)
print('T2 leyes del lenguaje', len(t.LEY), 'distintas', len(u), 'paquete voraz a mas de 0.4:', len(C))
# T3: tres testigos de 0.9 que fallan en sitios distintos
m = np.zeros(10, int); T = np.stack([m] * 3); T[0, 0] = T[1, 1] = T[2, 2] = 1; w = np.full(10, .1)
for l in (.9, .88, .85, .8): print('T3 testigos', l, 'par a par', round(l - .1, 3), 'consejo', round(t.consejo(T, [l] * 3, [1.] * 3, m, w), 4))
# T3: el consejo nunca rebaja al mejor par a par ni promete de mas (mundos al azar)
b = p = g = 0
for _ in range(2000):
    T = r.integers(0, 3, (3, 6)); T[1:] = np.where(r.random((2, 6)) < .6, T[0], T[1:]); y = np.where(r.random(6) < .7, T[0], r.integers(0, 3, 6)); m = np.where(r.random(6) < .7, T[0], r.integers(0, 3, 6)); w = r.dirichlet(np.ones(6)); a = T == y
    lo = list(a @ w); v = t.consejo(T, lo, lo, m, w); par = max(l - w[x != m].sum() for l, x in zip(lo, T)); b += v > w[m == y].sum() + 1e-6; p += v < par - 1e-6; g += v > max(par, 0) + 1e-6
print('T3 mundos 2000: promesas falsas', b, ', peor que par a par', p, ', mejor', g)
