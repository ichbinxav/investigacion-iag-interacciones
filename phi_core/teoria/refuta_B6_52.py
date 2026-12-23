"""Refuta 52: rival fuerte = indice invertido (por cada pregunta y respuesta, que leyes la dan, en bits). Sin arbol ni saludo, con preguntas cualesquiera."""
import numpy as np, time
x, y = np.divmod(np.arange(100), 5); T = np.unique(np.array([np.where(x < c, (a*x+b*y) % 5, (d*x+f*y) % 5) for c in (5, 10, 15) for a in range(5) for b in range(5) for d in range(5) for f in range(5)]), axis=0)
def mide(nom, T, n):
    r = np.random.default_rng(6); N, m = T.shape; I = [{int(v): int.from_bytes(np.packbits(T[:, q] == v, bitorder='little').tobytes(), 'little') for v in np.unique(T[:, q])} for q in range(m)]
    K = 2000; X = np.array([r.choice(m, n, replace=False) for _ in range(K)]); h = r.integers(0, N, K); Y = T[h[:, None], X]; XL, YL = X.tolist(), Y.tolist(); res = []
    t = time.perf_counter()
    for a, b in zip(XL, YL):
        z = -1
        for q, v in zip(a, b): z &= I[q][v]
        res.append(z)
    t1 = time.perf_counter()
    for a, b in zip(X, Y): np.flatnonzero((T[:, a] == b).all(1))
    t2 = time.perf_counter(); D = {tuple(f): i for i, f in enumerate(T[:, :n].tolist())}; Q = [tuple(T[i, :n].tolist()) for i in h]; t3 = time.perf_counter()
    for q in Q: D.get(q)
    t4 = time.perf_counter(); assert all(z >> int(i) & 1 for z, i in zip(res, h))
    q = [bin(z).count('1') for z in res]
    print(f'{nom} N={N} n={n}: indice {1e6*(t1-t)/K:.2f} us, lista numpy {1e6*(t2-t1)/K:.0f} us, tabla del saludo {1e6*(t4-t3)/K:.2f} us; leyes que quedan con preguntas al azar: media {np.mean(q):.2f}, unica en {np.mean(np.array(q)==1):.2f}')
mide('dos trozos', T, 8); mide('dos trozos', T, 12); mide('dos trozos', T, 24); mide('al azar', np.random.default_rng(0).integers(0, 2, (1024, 1024)), 26)
