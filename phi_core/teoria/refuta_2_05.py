"""Refutacion del 05: (a) formula del rango con programa propio; (b) busca pares de tablas distintas con la misma baraja r (conjetura r* <= n).
Baraja r = recuento de patrones de r casillas salvo permutar filas y columnas. Se resume con pesos al azar de 64 bits por clase: huella distinta => baraja distinta;
huellas iguales se comprueban aparte. uso: n m r"""
import sys, itertools as it, numpy as np, numba as nb, time, math
n, m, r = map(int, sys.argv[1:4]); t0 = time.time(); PF = list(it.permutations(range(n)))
@nb.njit
def generan(n, m, cap):
    "tablas con filas ordenadas y columnas ordenadas (al menos un representante por pieza)"
    q = m ** n; out = np.zeros((cap, n * n), nb.int8); k = 0; f = np.zeros(n, nb.int64); D = np.zeros((q, n), nb.int8)
    for a in range(q):
        x = a
        for j in range(n - 1, -1, -1): D[a, j] = x % m; x //= m
    while True:
        ok = True
        for j in range(n - 1):
            for i in range(n):
                a, b = D[f[i], j], D[f[i], j + 1]
                if a < b: break
                if a > b: ok = False; break
            if not ok: break
        if ok:
            if k < cap:
                for i in range(n): out[k, i * n:(i + 1) * n] = D[f[i]]
            k += 1
        i = n - 1
        while i >= 0 and f[i] == q - 1: i -= 1
        if i < 0: return out[:min(k, cap)], k
        f[i:] = f[i] + 1
def canon(cel):
    "forma canonica exacta de un patron ((i,j,v),...): filas y columnas usadas renombradas"
    F = sorted({c[0] for c in cel}); C = sorted({c[1] for c in cel}); mejor = None
    for p in it.permutations(range(len(F))):
        d = dict(zip(F, p)); col = {}
        for i, j, v in cel: col.setdefault(j, []).append((d[i], v))
        k = tuple(sorted(tuple(sorted(x)) for x in col.values()))
        if mejor is None or k < mejor: mejor = k
    return mejor
T, tot = generan(n, m, 3000000); print('tablas ordenadas', tot, round(time.time() - t0, 1), flush=True); assert tot == len(T)
S = list(it.combinations(range(n * n), r)); V = list(it.product(range(m), repeat=r)); rg = np.random.default_rng(1); W = {}; cache = {}
# clase de cada (S,v): se reduce S por forma para no canonizar todo
P = np.zeros((len(S), len(V)), np.uint64); forma = {}
for a, s in enumerate(S):
    fi = {}; co = {}; key = tuple((fi.setdefault(x // n, len(fi)), co.setdefault(x % n, len(co))) for x in s)
    if key not in forma:
        L = np.zeros(len(V), np.uint64)
        for b, v in enumerate(V):
            c = canon([(i, j, w) for (i, j), w in zip(key, v)])
            if c not in W: W[c] = rg.integers(0, 2 ** 64, dtype=np.uint64)
            L[b] = W[c]
        forma[key] = L
    P[a] = forma[key]
print('clases de patron', len(W), round(time.time() - t0, 1), flush=True); SA = np.array(S)
@nb.njit
def huellas(T, S, P, m):
    h = np.zeros(len(T), nb.uint64)
    for t in range(len(T)):
        z = nb.uint64(0)
        for a in range(len(S)):
            c = 0
            for x in S[a]: c = c * m + T[t, x]
            z += P[a, c]
        h[t] = z
    return h
h = huellas(T, SA, P, m); print('barajas distintas', len(set(h.tolist())), round(time.time() - t0, 1), flush=True)
def ct(t): A = t.reshape(n, n); return min(tuple(sorted(map(tuple, A[list(p)].T.tolist()))) for p in PF)
o = np.argsort(h, kind='stable'); H = h[o]; i = 0; piezas = 0; pares = []
while i < len(H):
    j = i
    while j < len(H) and H[j] == H[i]: j += 1
    c = {ct(T[o[k]]) for k in range(i, j)}; piezas += len(c)
    if len(c) > 1: pares.append(sorted(c))
    i = j
    if time.time() - t0 > 52: print('sin tiempo'); break
print('piezas', piezas, 'grupos de piezas distintas con la misma baraja', len(pares), pares[:3], round(time.time() - t0, 1))
