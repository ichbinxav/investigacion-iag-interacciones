"""Umbral pasivo: m celdas al azar de Z_p disfrazado. Fraccion de celdas NO vistas que quedan deducidas por algebra lineal mod p."""
import numpy as np, numba as nb, math
@nb.njit(cache=False)
def nucleo(A, p):
    m, N = A.shape; piv = -np.ones(N, np.int64); f = 0
    for c in range(N):
        i = f
        while i < m and A[i, c] == 0: i += 1
        if i == m: continue
        if i != f:
            for j in range(N): A[i, j], A[f, j] = A[f, j], A[i, j]
        v = 1; b = A[f, c]; e = p - 2
        while e:
            if e & 1: v = v * b % p
            b = b * b % p; e >>= 1
        for j in range(N): A[f, j] = A[f, j] * v % p
        for i in range(m):
            if i != f and A[i, c]:
                w = A[i, c]
                for j in range(c, N): A[i, j] = (A[i, j] - w * A[f, j]) % p
        piv[c] = f; f += 1
        if f == m: break
    L = [c for c in range(N) if piv[c] < 0]; K = np.zeros((N, len(L)), np.int64)
    for k in range(len(L)):
        K[L[k], k] = 1
        for c in range(N):
            if piv[c] >= 0: K[c, k] = (-A[piv[c], L[k]]) % p
    return K
def deduce(p, celdas, val):
    m = len(celdas); A = np.zeros((m, 3 * p), np.int64); i = np.arange(m); A[i, celdas // p] = 1; A[i, p + celdas % p] = 1; A[i, 2 * p + val] = p - 1; K = nucleo(A, p)
    h = np.random.default_rng(1).integers(1, p, (K.shape[1], 8)); H = K @ h % p; w = p ** np.arange(8); D = {int(k): z for z, k in enumerate(H[2 * p:] @ w)}
    S = ((H[:p, None] + H[None, p:2 * p]) % p) @ w; return np.array([[D.get(int(k), -1) for k in f] for f in S])
if __name__ == '__main__':
    r = np.random.default_rng(3); print('p, m/p, deducidas de las no vistas (media, minimo, maximo), errores, teoria fi^3')
    for p, rep in ((13, 60), (31, 30), (61, 12), (127, 5)):
        for x in (2., 2.4, 2.6, 2.754, 2.9, 3.2, 4., 5.):
            m = min(int(x * p), p * p); g = []; mal = 0
            for _ in range(rep):
                a, b, c = (r.permutation(p) for _ in range(3)); F = c[(a[:, None] + b) % p]; s = r.choice(p * p, m, False); T = deduce(p, s, F.ravel()[s]); q = np.ones(p * p, bool); q[s] = 0; t = T.ravel()[q]; g.append((t >= 0).mean()); mal += int(((t >= 0) & (t != F.ravel()[q])).sum())
            f = 1.
            for _ in range(5000): f = 1 - math.exp(-x * f * f)
            print(p, x, f'{np.mean(g):.3f} {min(g):.3f} {max(g):.3f}', 'errores', mal, f'teoria {f**3 if x >= 2.7538 else 0:.3f}', flush=True)
