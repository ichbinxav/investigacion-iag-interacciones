"""Refuta B4, resultado 42: comprobacion independiente de meseta = d-1 (tambien mod 3), y el coste escondido de la ruta 'sin tramo a ciegas'."""
import numpy as np, itertools as it, sys, time
def bola(n, p):
    "matrices invertibles por numero de pasos col_i += a*col_j; devuelve expresiones (columnas) por nivel"
    I = tuple(tuple(int(i == j) for j in range(n)) for i in range(n)); niv = {I: 0}; fr = [I]; k = 0
    while fr:
        k += 1; nu = []
        for A in fr:
            for i in range(n):
                for j in range(n):
                    if i != j:
                        for a in range(1, p):
                            B = A[:i] + (tuple((x + a * y) % p for x, y in zip(A[i], A[j])),) + A[i + 1:]
                            if B not in niv: niv[B] = k; nu.append(B)
        fr = nu
    return niv
for n, p in [(3, 2), (4, 2), (3, 3)]:
    niv = bola(n, p); V = np.array(list(it.product(range(p), repeat=n))); mal = tot = 0; vistos = set(); As = np.array(list(niv)); ks = np.array(list(niv.values()))
    for r in range(1, n):
        for f in it.combinations(V[1:], r):
            B = np.array(f); nu = V[~((V @ B.T) % p).any(1)]
            if len(nu) != p ** (n - r) or nu.tobytes() in vistos: continue
            vistos.add(nu.tobytes()); es = B.any(0); m = es.sum()
            if r >= m: continue
            d = min((x != 0).sum() for x in nu if x.any() and not x[~es].any()); ess = ((As @ B.T) % p).any(2).sum(1); k = ks[ess < m].min(); tot += 1; mal += k != d - 1
    print(f'n={n} mod {p}: {tot} subespacios, primera bajada distinta de d-1 en {mal}', flush=True)
