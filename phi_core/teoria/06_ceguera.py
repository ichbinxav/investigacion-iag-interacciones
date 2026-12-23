"""Comprobaciones exactas. A: ninguna pareja de cuadrados latinos se distingue con 3 celdas; cota q(q-1)/(2(n-1)). B: Z2^k contra Zn con unas 4 raiz(n) celdas."""
import itertools, math, sys
import numpy as np
def patron(L, S, a, b):
    v = {}; return tuple(v.setdefault(L[a[x]][b[y]], len(v)) for x, y in S)
def ley(L, S):
    "ley exacta del patron de coincidencias con etiquetas al azar (gamma al azar borra todo lo demas)"
    n = len(L); X = sorted({x for x, _ in S}); Y = sorted({y for _, y in S}); T = [(X.index(x), Y.index(y)) for x, y in S]; c = {}
    for a in itertools.permutations(range(n), len(X)):
        for b in itertools.permutations(range(n), len(Y)): p = patron(L, T, a, b); c[p] = c.get(p, 0) + 1
    t = sum(c.values()); return {k: v / t for k, v in c.items()}
def formas(n, q):
    "conjuntos de q celdas salvo permutar filas y columnas"
    vis = set()
    for S in itertools.combinations(itertools.product(range(n), repeat=2), q):
        R = {}; C = {}
        T = tuple((R.setdefault(x, len(R)), C.setdefault(y, len(C))) for x, y in S)
        k = min(tuple(sorted((p[x], y2) for x, y2 in ((x, y) for x, y in T))) for p in itertools.permutations(range(len(R)))) if len(R) <= 4 else T
        C2 = {}; k = tuple(sorted((x, C2.setdefault(y, len(C2))) for x, y in k))
        if k not in vis: vis.add(k); yield S
def tv(p, q): return .5 * sum(abs(p.get(k, 0) - q.get(k, 0)) for k in set(p) | set(q))
def latinos(n):
    "todos los cuadrados latinos con primera fila y columna ordenadas"
    L = [list(range(n))] + [[i] + [None] * (n - 1) for i in range(1, n)]; o = []
    def r(k):
        if k == n * n: o.append([f[:] for f in L]); return
        i, j = divmod(k, n)
        if i == 0 or j == 0: return r(k + 1)
        for s in range(n):
            if s not in L[i][:j] and all(L[h][j] != s for h in range(i)): L[i][j] = s; r(k + 1); L[i][j] = None
    r(0); return o
if __name__ == '__main__':
    for n, Q in ((4, 6), (5, 4)):
        M = latinos(n); print('orden', n, 'cuadrados reducidos', len(M))
        for q in range(2, Q + 1):
            peor = 0; nf = 0; malas = set()
            for S in formas(n, q):
                nf += 1; P = [ley(L, S) for L in M]
                for p in P[1:]:
                    d = tv(P[0], p)
                    if d > 1e-12: malas.add(S)
                    peor = max(peor, d)
            print(f'  q={q} formas={nf} peor TV={peor:.4f} cota={min(1, q*(q-1)/2/(n-1)):.4f} formas que informan={len(malas)}', list(malas)[:2], flush=True)
    r = np.random.default_rng(0); print('B: bloque s x s, cuenta de minirectangulos con las dos diagonales iguales; aviso si hay alguno')
    for k in (4, 6, 8, 10, 12):
        n = 2 ** k; s = math.ceil(.5 + math.sqrt(4 * math.sqrt(n) + .25)); t = s * (s - 1) / 2; mu = t * t / (n - 1); D = (~np.eye(s, dtype=bool))[:, :, None, None] & (~np.eye(s, dtype=bool))[None, None]; cota = 1 / (1 / mu + (1 + 2 / t) * (n - 1) / (n - 3)) - mu / (n - 1)
        for eta in (1., .8):
            g = [0, 0]
            for _ in range(400):
                a = r.choice(n, s, False); b = r.choice(n, s, False)
                for h in (0, 1):
                    F = (a[:, None] ^ b) if h == 0 else (a[:, None] + b) % n
                    F = np.where(r.random(F.shape) < eta, F, r.integers(n, size=F.shape)); E = F[:, None, :, None] == F[None, :, None, :]
                    g[h] += bool((E & E.transpose(1, 0, 2, 3) & D).any())
            q = s * s; print(f'  n={n} celdas={q} de {n*n} vivas={eta}: avisa en Z2^k {g[0]/400:.3f}, en Zn {g[1]/400:.3f}; TV medida>={(g[0]-g[1])/400:.3f}' + (f' demostrada>={cota:.3f}' if eta == 1 else '') + f'; tope con q: {min(1, eta**2*q*(q-1)/2/(n-1)):.3f}', flush=True)
