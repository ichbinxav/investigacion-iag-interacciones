"""24. Comprobacion exhaustiva de los teoremas del zigzag y del presupuesto, por fuerza bruta independiente."""
import itertools as it, sys, time
import numpy as np, numba as nb
def espacio(m, v): return list(it.product(range(v), repeat=m))
def celdas(P, R):
    d = {}
    for i, p in enumerate(P): d.setdefault(tuple(p[j] for j in R), []).append(i)
    return [sum(1 << i for i in c) for c in d.values()]
def difieren(m, v, k):
    "todos los conjuntos donde pueden diferir dos leyes binarias que leen <= k mandos"
    P = espacio(m, v); F = set()
    for R in it.combinations(range(m), k):
        C = celdas(P, R)
        for b in it.product((0, 1), repeat=len(C)): F.add(sum(c for c, x in zip(C, b) if x))
    F = np.array(sorted(F), dtype=np.uint64); D = set()
    for f in F: D.update((F ^ f).tolist())
    D.discard(0); return np.array(sorted(D), dtype=np.uint64), F
@nb.njit
def bruta(Cs, D):
    o = np.zeros(len(Cs), np.uint64)
    for a in range(len(Cs)):
        u = np.uint64(0)
        for d in D:
            if d & Cs[a] == 0: u |= d
        o[a] = u
    return o                      # puntos NO decididos
@nb.njit
def zigzag(Cs, T, n):
    "T[r, i] = celda (mascara) del punto i segun el conjunto de mandos r"
    o = np.zeros(len(Cs), np.uint64); uno = np.uint64(1); nr = len(T)
    for a in range(len(Cs)):
        C = Cs[a]
        for i in range(n):
            mal = False
            for r in range(nr):
                for q in range(r, nr):
                    K = C & T[r, i]
                    while True:
                        N = K
                        for j in range(n):
                            if (K >> np.uint64(j)) & uno: N |= C & (T[r, j] | T[q, j])
                        if N == K: break
                        K = N
                    if K & T[q, i] == 0: mal = True; break
                if mal: break
            if mal: o[a] |= uno << np.uint64(i)
    return o
def tabla(m, v, k):
    P = espacio(m, v); T = []
    for R in it.combinations(range(m), k):
        C = celdas(P, R); T.append([next(c for c in C if c >> i & 1) for i in range(len(P))])
    return np.array(T, dtype=np.uint64)
def t1(m, v, k, azar=None):
    n = v ** m; D, F = difieren(m, v, k)
    Cs = np.arange(2 ** n, dtype=np.uint64) if azar is None else np.random.default_rng(0).integers(0, 2 ** n, azar, dtype=np.uint64) & np.random.default_rng(1).integers(0, 2 ** n, azar, dtype=np.uint64)
    b = bruta(Cs, D); z = zigzag(Cs, tabla(m, v, k), n)
    txt = f'zigzag m={m} v={v} k={k}: {len(Cs)} conjuntos x {n} puntos, fallos {int((b != z).sum())}'
    if azar is None:
        t = np.array([bin(int(c)).count('1') for c in Cs[z == 0]]); txt += f'; minimo que lo decide todo {t.min()} (cota 2v^k-1={2*v**k-1 if m>=2*k else "-"}, fuerza 2k={v**min(m,2*k)})'
    print(txt, flush=True)
def t2(m, corte, v, k):
    "ley del presupuesto: datos = A sola y B sola, completas"
    P = espacio(m, v); D, F = difieren(m, v, k); A, B = range(corte), range(corte, m); idx = {p: i for i, p in enumerate(P)}
    solo = sum(1 << i for i, p in enumerate(P) if not any(p[j] for j in A) or not any(p[j] for j in B)); mal = casos = si = 0; S = np.uint64(solo); grupos = {}
    for f in F: grupos.setdefault(int(f & S), []).append(int(f))
    for y, G in grupos.items():
        V = set()
        for i, p in enumerate(P):
            if solo >> i & 1:
                for j in range(m):
                    for x in range(v):
                        q = p[:j] + (x,) + p[j+1:]; h = idx[q]
                        if solo >> h & 1 and (y >> i & 1) != (y >> h & 1): V.add(j)
        nd = 0
        for g in G: nd |= g ^ G[0]
        for i, p in enumerate(P):
            if solo >> i & 1: continue
            s = (not any(p[j] for j in A if j in V)) + (not any(p[j] for j in B if j in V)); ley = len(V) + s > k; casos += 1; si += ley; mal += ley != (not nd >> i & 1)
            if ley: mal += (y >> idx[tuple(x if j in V else 0 for j, x in enumerate(p))] & 1) != (G[0] >> i & 1)
    print(f'presupuesto m={m} corte={corte} v={v} k={k}: {len(F)} leyes, {len(grupos)} mundos vistos, {casos} compuestos, decididos {si}, fallos {mal}', flush=True)
if __name__ == '__main__':
    t = time.time(); t1(2,2,1); t1(3,2,1); t1(4,2,1); t1(3,2,2); t1(4,2,2); t1(2,3,1); t1(2,4,1); t1(5,2,2,3000); t1(3,3,1,20000)
    for a in ((2,1,2,1),(2,1,2,2),(3,1,2,1),(3,1,2,2),(4,2,2,1),(4,2,2,2),(4,1,2,2),(4,2,2,3),(4,1,2,3),(5,2,2,2),(3,1,3,1),(3,1,3,2)): t2(*a)
    print('segundos', round(time.time() - t, 1))
