"""Pieza 6x6x6 ya guardada; universo nuevo con otros nombres y k casillas. Completar solo lo que dicen TODAS las colocaciones compatibles."""
import math, time
import numpy as np, numba as nb
n = 6
@nb.njit
def busca(T, ca, cb, cv, k, tope):
    n = 6; f = np.full(n, -1); c = np.full(n, -1); s = np.full(n, -1); uf = np.zeros(n, nb.boolean); uc = np.zeros(n, nb.boolean); us = np.zeros(n, nb.boolean); vis = np.zeros((n, n, n), np.int64); cnt = np.zeros(2, np.int64)
    # variables: 0..5 filas, 6..11 columnas, alternadas; las salidas se deducen
    nf = np.zeros(n); nc = np.zeros(n)
    for i in range(k): nf[ca[i]] += 1; nc[cb[i]] += 1
    of = np.argsort(-nf); oc = np.argsort(-nc); sol = 0; nod = 0
    pila = np.zeros(13, np.int64); marca = np.zeros((13, n), np.int64); nm = np.zeros(13, np.int64); d = 0; pila[0] = 0
    while d >= 0:
        # deshacer lo puesto en d
        x = of[d // 2] if d % 2 == 0 else oc[d // 2]
        A, U = (f, uf) if d % 2 == 0 else (c, uc)
        if A[x] >= 0:
            U[A[x]] = False; A[x] = -1
            for i in range(nm[d]): us[s[marca[d, i]]] = False; s[marca[d, i]] = -1
            nm[d] = 0
        y = pila[d]
        while y < n and U[y]: y += 1
        if y >= n: d -= 1; continue
        pila[d] = y + 1; A[x] = y; U[y] = True; nod += 1; ok = True
        if nod > tope: return vis, -1
        for i in range(k):
            if (ca[i] == x if d % 2 == 0 else cb[i] == x) and f[ca[i]] >= 0 and c[cb[i]] >= 0:
                t = T[f[ca[i]], c[cb[i]]]; v = cv[i]
                if s[v] < 0 and not us[t]: s[v] = t; us[t] = True; marca[d, nm[d]] = v; nm[d] += 1
                elif s[v] != t: ok = False; break
        if not ok: continue
        if d == 2 * n - 1:
            sol += 1; inv = np.full(n, -1)
            for v in range(n):
                if s[v] >= 0: inv[s[v]] = v
            for a in range(n):
                for b in range(n):
                    t = inv[T[f[a], c[b]]]
                    if t >= 0: vis[a, b, t] += 1
            continue
        d += 1; pila[d] = 0
    return vis, sol
def prueba(T, X, rg, k, tope=2_000_000):
    p = rg.permutation(36)[:k]; a, b = p // 6, p % 6; vis, sol = busca(T, a, b, X[a, b], k, tope)
    if sol <= 0: return sol, 0, 0
    m = vis.max(2) == sol; m[a, b] = False; return sol, int(m.sum()), int((vis.argmax(2) == X)[m].sum())
Z = np.add.outer(np.arange(6), np.arange(6)) % 6; t0 = time.time(); lG = 3 * math.log2(720)
print('suelo por contar: al azar', round(lG / math.log2(6), 1), ' Z6', round(math.log2(720 ** 3 / 72) / math.log2(6), 1), 'casillas')
for tipo in ('azar', 'Z6', 'MAX'):
    for k in (8, 10, 12, 14, 16, 20):
        R = []; F = []
        for sem in range(60):
            rg = np.random.default_rng([k, sem, len(tipo)]); mk = lambda: rg.integers(0, 6, (6, 6)) if tipo == 'azar' else Z if tipo == 'Z6' else np.maximum.outer(np.arange(6), np.arange(6))
            T = mk(); X = rg.permutation(6)[T[rg.permutation(6)][:, rg.permutation(6)]]; R.append(prueba(T, X, rg, k)); F.append(prueba(T, rg.integers(0, 6, (6, 6)), rg, k)[0])
            if time.time() - t0 > 50: break
        R = np.array(R); F = np.array(F); print(f'{tipo:5s} k={k:2d} N={len(R)} completa {100*R[:,1].mean()/(36-k):5.1f}% de lo no visto, errores {int((R[:,1]-R[:,2]).sum())}, sin acabar {np.mean(R[:,0]<0):.2f}; tabla ajena al azar: encaja {np.mean(F>0):.2f} sin acabar {np.mean(F<0):.2f}  cota {min(1,2**(lG-k*math.log2(6))):.3f}', flush=True)
        if time.time() - t0 > 50: break
