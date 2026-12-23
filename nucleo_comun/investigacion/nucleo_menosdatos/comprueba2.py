"""El programa (sucesos, umbral) coincide con la definición directa del teorema 1 en 4000 casos al azar con empates."""
import math, numpy as np, metodo as M
g = np.random.default_rng(5); mal = 0
for _ in range(4000):
    n, T = g.integers(1, 9), g.integers(2, 7); V = g.integers(0, 6, (n, T)).astype(float); V[g.random((n, T)) < .2] = -np.inf; V[:, -1] = -np.inf
    F = g.integers(0, 2, (n, T)).astype(float); F[:, -1] = 0; d = g.random(n) < .7; k = int(g.integers(0, 4)); u = M.umbral(M.sucesos(V, F), d, k); ok = True; best = math.inf
    for c in np.unique(V[d][np.isfinite(V[d])])[::-1]:
        W = V[d] >= c; t = np.where(W.any(1), W.argmax(1), T - 1); ok &= F[d][np.arange(d.sum()), t].sum() <= k
        if ok: best = c
    # el programa solo guarda valores que cambian alguna parada: se comparan las paradas, no el número
    par = lambda x: np.where((V[d] >= x).any(1), (V[d] >= x).argmax(1), T - 1); mal += not np.array_equal(par(u), par(best))
print('discrepancias', mal, 'de 4000')
