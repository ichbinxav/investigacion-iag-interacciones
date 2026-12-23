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
for p in (31, 101, 251, 1009):
    A = orden(P3, p); B = orden(P3+M, p); r = random.Random(11)
    for L in ('todos', 4, 6, 8, 12):
        if L == 'todos': t = np.nonzero(A[0] > 0)[0]
        else:
            t = []
            for _ in range(3000):
                a, b = 1, 0
                for _ in range(L): ga, gb = P3[r.randrange(3)]; a, b = ga*a % p, (ga*b+gb) % p
                t.append(a*p+b)
            t = np.array(t)
        z = [100*(B[k][t].sum()/A[k][t].sum()-1) for k in range(4)]
        print(f'mod {p:4d} objetivos {L!s:5s}: longitud {z[0]:6.1f} %  expansiones: al generar {z[1]:+6.1f} %, al sacar {z[2]:+6.1f} %, capa entera {z[3]:+6.1f} %')
