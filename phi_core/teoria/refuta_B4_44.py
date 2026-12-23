"""Refuta B4, resultado 44. (1) mirando datos al azar, eliminacion mod m encuentra las entradas sin revisar C(n,k) grupos, en TODOS los mundos ciegos con m=2 y 3 que se midieron;
(2) la parada k*m^-t es falsa para funciones ciegas no latinas."""
import numpy as np, itertools as it, math, time
r = np.random.default_rng(0)
def gauss(A, y, m):
    "solucion unica de A c = y mod m (m primo), o None"
    M = np.c_[A, y] % m; n = A.shape[1]; f = 0
    for c in range(n):
        p = np.flatnonzero(M[f:, c])
        if not len(p): return None
        p = p[0] + f; M[[f, p]] = M[[p, f]]; M[f] = M[f] * pow(int(M[f, c]), -1, m) % m
        o = M[:, c].copy(); o[f] = 0; M = (M - o[:, None] * M[f]) % m; f += 1
    return None if M[f:].any() else M[:n, n]
for m, n, k, N in [(3, 24, 3, 40), (3, 48, 3, 64), (2, 64, 3, 90), (3, 200, 5, 220)]:
    ok = 0; T = 10 if n < 1000 else 3; t = time.process_time()
    for _ in range(T):
        R = sorted(r.choice(n, k, replace=False)); P = [r.permutation(m) for _ in range(k + 1)]; X = r.integers(0, m, (N, n))
        y = P[k][sum(P[j][X[:, R[j]]] for j in range(k)) % m]; c = gauss(np.c_[X, np.ones(N, int)], y, m); ok += c is not None and list(np.flatnonzero(c[:n])) == list(R)
    print(f'solo mirar m={m} n={n} k={k}: {N} datos al azar, acierta {ok}/{T}, {(time.process_time()-t)/T:.3f} s; grupos C(n,k) = {math.comb(n,k)}', flush=True)



# todos los cubos latinos 3x3x3: tres cuadrados latinos apilados
Q = [q for q in (np.array(f).reshape(3, 3) for f in it.product(range(3), repeat=9)) if all(len(set(a)) == 3 for a in [*q, *q.T])]
C = [np.stack(z) for z in it.product(Q, repeat=3) if all(len({int(z[a][i, j]) for a in range(3)}) == 3 for i in range(3) for j in range(3))]
I = np.indices((3, 3, 3)); af = {((a * I[0] + b * I[1] + c * I[2] + d) % 3).tobytes() for a in (1, 2) for b in (1, 2) for c in (1, 2) for d in range(3)}
print('cubos latinos de orden 3:', len(C), ' de ellos a*x+b*y+c*z+d mod 3:', sum(z.astype(I.dtype).tobytes() in af for z in C))
# ciega no latina: Y = 1 si x1+x2 = 0 mod 4
t = 6; F = 0; n = 20000
for _ in range(n):
    X = r.integers(0, 4, (t, 4)); F += all((a + b) % 4 // 1 == 0 if (c + d) % 4 == 0 else (a + b) % 4 != 0 for a, b, c, d in X)
print(f'ciega no latina m=4 k=2 t={t}: parar a la primera {F/n:.4f}; cota del resumen k*m^-t = {2*4.**-t:.5f}; cota correcta k(1-G)^t = {2*.625**t:.4f}')
