"""PHI-11..20: ¿de donde puede salir '+104,38 % de expansiones'? Macros frente a primitivas con
tres formas de contar y objetivos de distinto largo. Busqueda en el grupo afin."""
import random, numpy as np
P3 = [(1, 1), (2, 0), (3, 0)]; M = [(9, 0), (4, 0), (2, 2)]
def orden(ops, p):
    pop = np.full(p*p, -1, np.int64); gen = pop.copy(); dist = pop.copy(); cap = pop.copy()
    fr = np.array([p]); pop[p] = gen[p] = dist[p] = cap[p] = 0; base = 1; h = k = 0
    while len(fr):
        a, b = fr//p, fr % p; k += 1
        nx = np.stack([(ga*a % p)*p+(ga*b+gb) % p for ga, gb in ops], 1).ravel(); _, pr = np.unique(nx, return_index=True)
        m = np.zeros(len(nx), bool); m[pr] = True; pos = np.nonzero(m & (dist[nx] < 0))[0]; y = nx[pos]
        gen[y] = h+pos+1; dist[y] = k; pop[y] = (base+np.arange(len(y)))*len(ops); base += len(y); h += len(nx); cap[y] = h; fr = y
    return dist, gen, pop, cap
