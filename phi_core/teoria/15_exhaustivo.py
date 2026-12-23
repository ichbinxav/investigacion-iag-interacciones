"""Exhaustivo: todas las tablas n x m sobre q valores con exactamente k filas distintas, y todas las mascaras de casillas vistas.
Comprueba A (lo no visto queda fijado <=> particion unica y cada (tipo, contexto) visto) y B (cotas del numero minimo de casillas)."""
import itertools as it, sys, time
import numpy as np
def particiones(n, k):
    "asignaciones canonicas de n cosas a k tipos no vacios"
    for h in it.product(range(k), repeat=n):
        v = []; [v.append(a) for a in h if a not in v]
        if v == list(range(k)): yield h
def corre(n, m, q, k, reduce=False):
    T = np.array(list(it.product(range(q), repeat=n * m)), np.int8).reshape(-1, n, m); nf = np.array([len({tuple(f) for f in t}) for t in T]); K = T[nf <= k]
    H = [h for j in range(1, k + 1) for h in particiones(n, j)]; res = dict(tablas=0, pares=0, malA=0, malB=0, baja=0, alta=0, entre=0, fijados=0)
    M = np.array(list(it.product([0, 1], repeat=n * m)), bool).reshape(-1, n, m); tam = M.sum((1, 2))
    for t in T[nf == k]:
        if reduce and t[0].any(): continue      # sin perder nada: en cada contexto se renombran los valores
        res['tablas'] += 1; dif = (K != t).reshape(len(K), -1); dif = dif[dif.any(1)]
        # la mascara fija la tabla <=> toda otra tabla de <=k tipos difiere en algo visto
        fija = ~((M.reshape(len(M), -1).astype(np.int16) @ dif.T.astype(np.int16)) == 0).any(1)
        ids = {}; h = tuple(ids.setdefault(tuple(f), len(ids)) for f in t)
        # A, calculado por otro camino: numero de particiones en <=k tipos sin choques, y cobertura
        choque = np.zeros((len(M), n, n), bool)
        for a in range(n):
            for b in range(a): choque[:, a, b] = (M[:, a] & M[:, b] & (t[a] != t[b])).any(1)
        val = np.zeros(len(M), int)
        for g in H:
            s = np.zeros((n, n), bool)
            for a in range(n):
                for b in range(a): s[a, b] = g[a] == g[b]
            val += ~(choque & s).any((1, 2))
        cub = np.ones(len(M), bool)
        for i in range(k): cub &= M[:, [x for x in range(n) if h[x] == i]].any(1).all(1)
        otro = ((val == 1) & cub) | M.all((1, 2))
        res['pares'] += len(M); res['malA'] += int((otro != fija).sum()); res['fijados'] += int(fija.sum())
        F = [t[h.index(i)] for i in range(k)]
        TD = [min(len(c) for r in range(m + 1) for c in it.combinations(range(m), r) if all((F[i][list(c)] != F[j][list(c)]).any() for j in range(k) if j != i)) for i in range(k)]
        ni = [h.count(i) for i in range(k)]; lo = sum(max(m, a * d) for a, d in zip(ni, TD)); hi = k * m + sum((a - 1) * d for a, d in zip(ni, TD)); mn = int(tam[fija].min())
        res['malB'] += not lo <= mn <= hi; res['baja'] += mn == lo; res['alta'] += mn == hi; res['entre'] += lo < mn < hi
    return res
for a in [(3, 2, 2, 2), (3, 3, 2, 2), (4, 2, 2, 2), (4, 2, 2, 3), (5, 2, 2, 2), (3, 2, 3, 2), (4, 3, 2, 2)] + ([(4, 3, 2, 3)] if len(sys.argv) > 1 else []):      # el ultimo no cupo en 58 s: sin comprobar
    if len(sys.argv) > 1 and str(a) != sys.argv[1]: continue
    t = time.time(); print('n,m,q,k', a, corre(*a, reduce=a == (4, 3, 2, 3)), round(time.time() - t, 1), 's', flush=True)
