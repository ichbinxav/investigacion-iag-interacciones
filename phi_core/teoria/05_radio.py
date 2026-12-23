"""Exhaustivo: que puede saber la memoria con r casillas por universo e infinitos universos con nombres nuevos.
Uso: 05_radio.py n m renombra_salidas(0/1)"""
import sys, itertools, hashlib, time
import numpy as np, numba as nb
n, m, ren = map(int, sys.argv[1:4]); N = n * n; t0 = time.time()
P = list(itertools.permutations(range(n))); Q = list(itertools.permutations(range(m))) if ren else [tuple(range(m))]
CEL = np.array([[p[i] * n + q[j] for i in range(n) for j in range(n)] for p in P for q in P]); SAL = np.array(Q); POT = m ** np.arange(N)
@nb.njit
def orbitas(CEL, SAL, POT, tot, N, m):
    visto = np.zeros(tot, np.uint8); R = []; d = np.zeros(N, np.int64)
    for t in range(tot):
        if visto[t]: continue
        R.append(t); x = t
        for i in range(N): d[i] = x % m; x //= m
        for a in range(CEL.shape[0]):
            for b in range(SAL.shape[0]):
                k = 0
                for i in range(N): k += SAL[b, d[CEL[a, i]]] * POT[i]
                visto[k] = 1
    return np.array(R)
R = orbitas(CEL, SAL, POT, m ** N, N, m); D = (R[:, None] // POT) % m
# conjuntos de casillas, uno por clase
def clases(r):
    v = set(); o = []
    for S in itertools.combinations(range(N), r):
        if S in v: continue
        o.append(S); v.update(tuple(sorted(c[list(S)])) for c in CEL)
    return o
print(f'n={n} m={m} renombra_salidas={ren} piezas distintas={len(R)} seg={time.time()-t0:.1f}', flush=True)
prev = np.zeros(len(R), int); C = {r: clases(r) for r in range(1, N + 1)}
rango = len(R) <= 1000; hecho = False
for r in range(1, N + 1):
    fir = [hashlib.blake2b(digest_size=12) for _ in R]; M = []
    for S in C[r]:
        pot = m ** np.arange(r); B = CEL[:, list(S)]
        H = np.zeros((len(R), m ** r)) if rango else None
        for i, d in enumerate(D):
            X = d[B]; Z = np.sort(np.concatenate([s[X] @ pot for s in SAL])); fir[i].update(Z.tobytes())
            if rango: np.add.at(H[i], Z, 1.)
        if rango: M.append(H @ H.T / H[0].sum() ** 2)
    ids = {}; g = np.array([ids.setdefault(f.digest(), len(ids)) for f in fir])
    rk = np.linalg.matrix_rank(sum(M) / len(M), tol=1e-12, hermitian=True) if rango else -1
    # orbitas de tablas con <= r casillas distintas de 0 (solo vale sin renombrar salidas)
    teo = -1
    if not ren: teo = int(((D != 0).sum(1) <= r).sum())
    print(f'r={r:2d} clases indistinguibles={len(ids):6d}/{len(R)} rango={rk} teorema={teo} seg={time.time()-t0:.1f}', flush=True)
    if len(ids) == len(R):
        if not hecho: print('RADIO r* =', r); hecho = True
        if not rango: break
    elif len(ids) > .5 * len(R):
        u, c = np.unique(g, return_counts=True); k = u[c > 1][0]; w = np.where(g == k)[0][:2]; print('   ejemplo confundible:', D[w[0]].reshape(n, n).tolist(), D[w[1]].reshape(n, n).tolist())
