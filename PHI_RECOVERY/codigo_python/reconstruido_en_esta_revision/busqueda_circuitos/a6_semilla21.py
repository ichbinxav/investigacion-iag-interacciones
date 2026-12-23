"""PHI-21: ¿hay semilla, longitud de palabra y orden de operadores que den a la vez
1.396.119 (unidireccional) y 26.058 (bidireccional)? Tres formas de contar la unidireccional."""
from collections import deque
from itertools import permutations
import random, sys, numpy as np
sys.path.insert(0, sys.argv[1])
p = 1009; BASE = [(1, 1), (2, 0), (3, 0)]
def orden(ops):
    """posicion de salida de la cola (pop) y evaluacion en que se genera cada estado (gen)"""
    pop = np.full(p*p, -1, np.int64); gen = np.full(p*p, -1, np.int64); dist = np.full(p*p, -1, np.int16)
    fr = np.array([p]); pop[p] = 0; gen[p] = 0; dist[p] = 0; base = 1; hechas = 0; k = 0; ini = [0]
    while len(fr):
        a, b = fr//p, fr % p; k += 1
        nx = np.stack([(ga*a % p)*p+(ga*b+gb) % p for ga, gb in ops], 1).ravel()
        nuevo = dist[nx] < 0; _, prim = np.unique(nx, return_index=True)
        m = np.zeros(len(nx), bool); m[prim] = True; pos = np.nonzero(m & nuevo)[0]; y = nx[pos]
        gen[y] = hechas+pos+1; dist[y] = k; pop[y] = base+np.arange(len(y)); base += len(y); hechas += len(nx); fr = y; ini.append(hechas)
    return pop, gen, dist, np.array(ini)
TAB = {perm: orden(perm) for perm in permutations(BASE)}
M_U, M_B = 1396119, 26058
def palabra(sel, ops):
    a, b = 1, 0
    for i in sel: ga, gb = ops[i]; a, b = ga*a % p, (ga*b+gb) % p
    return a*p+b
def modelos(s):
    for L in range(6, 19):
        r = random.Random(s); yield f'choice L={L}', [[r.randrange(3) for _ in range(L)] for _ in range(40)]
        r = random.Random(s); yield f'choices L={L}', [r.choices(range(3), k=L) for _ in range(40)]
        g = np.random.default_rng(s); yield f'np L={L}', [list(g.integers(0, 3, L)) for _ in range(40)]
        g = np.random.default_rng(s); yield f'np choice L={L}', [list(g.choice(3, L)) for _ in range(40)]
    for lo in range(1, 13):
        for hi in range(max(lo+1, 10), 21):
            r = random.Random(s); yield f'randint({lo},{hi})', [[r.randrange(3) for _ in range(r.randint(lo, hi))] for _ in range(40)]
n = 0
for s in [21, 20, 22, 0, 1, 2, 3, 7, 42, 123, 1009, 2026, 11, 12, 13, 2025, 1234, 99]:
    for nom, sels in modelos(s):
        for perm, (pop, gen, dist, ini) in TAB.items():
            t = np.array([palabra(x, perm) for x in sels]); n += 1
            v = {'saca': int(3*pop[t].sum()), 'genera': int(gen[t].sum()), 'saca+1': int(3*(pop[t]+1).sum()), 'capa': int(ini[dist[t]].sum())}
            for k, x in v.items():
                if x == M_U: print('ACIERTO uni', s, nom, perm, k, 'dist media', dist[t].mean(), flush=True)
print('combinaciones probadas', n)
