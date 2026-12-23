"""42. Experimento: aprender f(x)=g(Bx) (x en {0,1}^n, B r x n, g tabla de r bits) con M ejemplos AL AZAR.
A: tabla en los mandos crudos.  B: buscar la representacion por su invariante (soporte de Fourier, umbral 2^-r,
granularidad) y luego tabla sobre r rasgos XOR.  C: igual que B pero con el umbral elegido por los datos (no sabe r).
Imprime acierto medio en datos aparte."""
import numpy as np, sys
def wht(h):
    h = h.copy(); k = 1
    while k < len(h):
        h = h.reshape(-1, 2 * k); a, b = h[:, :k].copy(), h[:, k:].copy(); h[:, :k], h[:, k:] = a + b, a - b; h = h.reshape(-1); k *= 2
    return h
pc = np.vectorize(lambda v: bin(int(v)).count('1') & 1)
def rasgos(S, X): return np.stack([pc(X & s) for s in S], 1) if S else np.zeros((len(X), 0), int)
def base(vs):
    B = []; piv = []
    for v in vs:
        w = int(v)
        for b in B: w = min(w, w ^ b)
        if w: B.append(w)
    return B
def tabla(F, y, Ft, y0):
    d = {}
    for f, t in zip(map(tuple, F), y): d.setdefault(f, []).append(t)
    m = {k: round(np.mean(v)) for k, v in d.items()}
    return np.array([m.get(tuple(f), y0) for f in Ft])
def corre(n, r, M, rng):
    while True:
        Bm = [int(rng.integers(1, 2 ** n)) for _ in range(r)]
        if len(base(Bm)) == r: break
    g = rng.integers(0, 2, 2 ** r)
    f = lambda X: g[rasgos(Bm, X) @ (2 ** np.arange(r))]
    X = rng.integers(0, 2 ** n, M); y = f(X); Xt = rng.integers(0, 2 ** n, 2000); yt = f(Xt); y0 = round(y.mean())
    A = (tabla(X[:, None], y, Xt[:, None], y0) == yt).mean()
    h = np.zeros(2 ** n); np.add.at(h, X, 1 - 2 * y); c = wht(h) / M; c[0] = 0
    o = np.argsort(-np.abs(c))
    Sb = base([s for s in o if abs(c[s]) > 2.0 ** -r])
    Bacc = (tabla(rasgos(Sb, X), y, rasgos(Sb, Xt), y0) == yt).mean()
    # C: prefijos de direcciones (por |c|, independientes); se elige el prefijo que mejor acierta en validacion
    k = M * 2 // 3; best = (-1, []); S = []
    for s in [None] + list(o[:60]):
        if s is not None:
            S2 = base(S + [s])
            if len(S2) == len(S): continue
            S = S2
        a = (tabla(rasgos(S, X[:k]), y[:k], rasgos(S, X[k:]), y0) == y[k:]).mean()
        if a > best[0]: best = (a, S)
        if len(S) >= 8: break
    Cacc = (tabla(rasgos(best[1], X), y, rasgos(best[1], Xt), y0) == yt).mean()
    return A, Bacc, Cacc
n, r = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(42)
for M in map(int, sys.argv[3:]):
    R = np.array([corre(n, r, M, rng) for _ in range(20)])
    print(f'n={n} r={r} M={M}: tabla cruda {R[:,0].mean():.3f}  representacion(umbral teorico) {R[:,1].mean():.3f}  representacion(sin saber r) {R[:,2].mean():.3f}')
