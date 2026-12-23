"""Reparar por el rastro frente a: no hacer nada, repasar todas las casillas, y reaprender. Ruido: con prob. eps la respuesta es otra al azar.
Ley: 6 tablas en cadena, z_i = T_i[a_i, z_{i-1}], 4 simbolos. Cambian k casillas usadas. El tamano S = 24 A crece y lo que cambia no."""
import sys, math, time
import numpy as np
from numba import njit
P, Q, EPS = 6, 4, .1
@njit(cache=False)
def corre(T, X, Z):
    for t in range(len(X)):
        z = X[t, 0]; Z[t, 0] = z
        for i in range(P): z = T[i, X[t, i + 1], z]; Z[t, i + 1] = z
@njit(cache=False)
def ganancias(T, X, Y, Z, poda):
    """mejor arreglo de UNA casilla: aciertos que gana. poda=True: solo casillas por las que pasa un fallo, y se para cuando
    los fallos que quedan no dan ni para empatar (ganancia <= fallos que pasan por la casilla). Devuelve tambien el trabajo hecho."""
    m = len(X); A = T.shape[1]; S = P * A * Q; nf = np.zeros(S, np.int64); cab = -np.ones(S, np.int64); sig = -np.ones(m * P, np.int64)
    for t in range(m):
        f = Z[t, P] != Y[t]
        for i in range(P): c = (i * A + X[t, i + 1]) * Q + Z[t, i]; nf[c] += f; sig[t * P + i] = cab[c]; cab[c] = t * P + i
    trab = 0; mej = 0; bc = -1; bv = -1
    orden = np.argsort(-nf) if poda else np.arange(S)
    for c in orden:
        if poda and nf[c] <= mej: break
        i = c // (A * Q); a = (c // Q) % A; z0 = c % Q; v0 = T[i, a, z0]
        for v in range(Q):
            if v == v0: continue
            trab += 1; g = 0; h = cab[c]
            while h >= 0:
                t = h // P; z = v
                for j in range(i + 1, P): z = T[j, X[t, j + 1], z]
                trab += P - i; g += (z == Y[t]) - (Z[t, P] == Y[t]); h = sig[h]
            if g > mej: mej = g; bc = c; bv = v
    return mej, bc, bv, trab
def repara(T, X, Y, precio, poda, tope=99):
    "arregla casilla a casilla mientras la ganancia en verosimilitud pague el precio de decir cual"
    T = T.copy(); Z = np.zeros((len(X), P + 1), np.int64); lam = math.log((1 - EPS) * (Q - 1) / EPS); W = 0; k = 0
    while k < tope:
        corre(T, X, Z); g, c, v, w = ganancias(T, X, Y, Z, poda); W += w
        if c < 0 or g * lam <= precio: break
        i, r = divmod(c, T.shape[1] * Q); T[i, r // Q, r % Q] = v; k += 1
    return T, W, k
def reaprende(X, Zr, A):
    "rival con VENTAJA: ve cada paso intermedio (con el mismo ruido), asi que solo tiene que contar. Casilla no vista: 0"
    N = np.zeros((P, A, Q, Q))
    for i in range(P): np.add.at(N, (i, X[:, i + 1], Zr[:, i, 0], Zr[:, i, 1]), 1)
    return N.argmax(-1)
def entradas(r, m, A):
    "cuatro contextos frecuentes (60%) y el resto repartido: lo que pesa cada casilla frecuente no depende de A"
    a = np.where(r.random((m, P)) < .6, r.integers(0, 4, (m, P)), r.integers(0, A, (m, P))); return np.concatenate([r.integers(0, Q, (m, 1)), a], 1)
def mundo(r, A, k):
    L = np.argsort(r.random((P, A, Q)), -1); M = L.copy(); C = r.permutation(P * 4 * Q)[:k]
    for c in C: i, a, z = c // (4 * Q), (c // Q) % 4, c % Q; M[i, a, z] = (L[i, a, z] + r.integers(1, Q)) % Q
    return L, M
def error(T, M, X): Z = np.zeros((len(X), P + 1), np.int64); U = Z.copy(); corre(T, X, Z); corre(M, X, U); return float((Z[:, P] != U[:, P]).mean())
if __name__ == '__main__':
    k, R, A = map(int, sys.argv[1:4]); print(f'k={k} S={P*A*Q} rep={R} | m | nada | rastro | todas, precio S | todas, precio rastro | reaprender con ventaja | trabajo rastro/todas (miles) | arreglos de mas (rastro) | rastro-todasS (ee) | poda exacta')
    for m in map(int, sys.argv[4].split(',')):
        F = []; ig = True
        for s in range(R):
            r = np.random.default_rng([16, k, A, m, s]); L, M = mundo(r, A, k); X = entradas(r, m, A); Xt = entradas(r, 4000, A); Z = np.zeros((m, P + 1), np.int64); corre(M, X, Z); Y = Z[:, P].copy(); f = r.random(m) < EPS; Y[f] = (Y[f] + r.integers(1, Q, f.sum())) % Q
            B = Z[:, 1:].copy(); f = r.random(B.shape) < EPS; B[f] = (B[f] + r.integers(1, Q, f.sum())) % Q; S = P * A * Q; pr = math.log(3 * min(S, m * P))
            U = Z.copy(); corre(L, X, U); ig &= ganancias(L, X, Y, U, True)[0] == ganancias(L, X, Y, U, False)[0]
            a, wa, n = repara(L, X, Y, pr, True); b, wb, _ = repara(L, X, Y, math.log(3 * S), False); d, _, _ = repara(L, X, Y, pr, False); c = reaprende(X, np.stack([Z[:, :-1], B], -1), A)
            F.append([error(q, M, Xt) for q in (L, a, b, d, c)] + [wa / 1e3, wb / 1e3, max(0, n - k)])
        F = np.array(F); d = F[:, 1] - F[:, 2]; u = F.mean(0); print(f'{m:4d} | ' + ' | '.join(f'{x:.4f}' for x in u[:5]) + f' | {u[5]:.1f}/{u[6]:.1f} | {u[7]:.2f} | {d.mean():+.4f} ({d.std() / R ** .5:.4f}) | {ig}', flush=True)
