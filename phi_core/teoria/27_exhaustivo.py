"""Comprueba a lo bruto los teoremas de 27.md en casos pequenos. Mundo: bolsa que empieza vacia, '+' mete, '-' saca (vacia se queda vacia), se ve solo 'vacia?'."""
import itertools, time, numpy as np
def real(w):
    h = 0; r = []
    for c in w: h = h + 1 if c == '+' else max(0, h - 1); r.append(h)
    return r
def maquinas(K):
    "todas las maquinas de K casillas con inicio 0: columnas f (mas), g (menos), v (dice vacia)"
    M = np.array(np.meshgrid(*[np.arange(K)] * (2 * K), indexing='ij'), np.int8).reshape(2 * K, -1).T; V = np.array(list(itertools.product((0, 1), repeat=K - 1)), np.int8); V = np.c_[np.ones(len(V), np.int8), V]
    return np.repeat(M[:, :K], len(V), 0), np.repeat(M[:, K:], len(V), 0), np.tile(V, (len(M), 1))
def vivas(Q, w):
    f, g, v = Q; i = np.arange(len(f)); z = np.zeros(len(f), np.int8); ok = np.ones(len(f), bool)
    for c, h in zip(w, real(w)): z = (f if c == '+' else g)[i, z]; ok &= v[i, z] == (h == 0)
    return ok
def cuentan(Q, viv, n):
    "tras cada camino dentro de 0..n: la casilla de altura h es siempre la misma y + y - se mueven como en los numeros"
    f, g, v = (x[viv] for x in Q); i = np.arange(len(f)); H = [np.zeros(len(f), np.int8)]
    for h in range(n): H.append(f[i, H[-1]])
    ok = np.ones(len(f), bool)
    for h in range(1, n + 1): ok &= g[i, H[h]] == H[h - 1]
    return ok
if __name__ == '__main__':
    t = time.time()
    for K in (2, 3):                                   # T1: la palabra mas corta que mata a todas las maquinas de K casillas
        Q = maquinas(K)
        for L in range(1, 2 * K + 1):
            r = [''.join(w) for w in itertools.product('+-', repeat=L) if not vivas(Q, w).any()]
            print('T1 K', K, 'pasos', L, 'palabras que agotan', r)
    for n in (2, 3):                                   # T2 y T3, contra TODAS las maquinas de n+1 casillas (+ y - desconocidas)
        Q = maquinas(n + 1); print('maquinas', n + 1, len(Q[0]))
        for M in itertools.chain.from_iterable(itertools.combinations(range(1, n + 1), k) for k in range(1, n + 1)):
            v = vivas(Q, ''.join('+' * m + '-' * m for m in M)); print('T2 n', n, 'montes', M, 'vivas', int(v.sum()), 'cuentan todas', bool(cuentan(Q, v, n).all()))
        if n == 2:
            for L in range(1, 7):
                r = [''.join(w) for w in itertools.product('+-', repeat=L) if max(real(w)) <= n and (lambda v: v.any() and cuentan(Q, v, n).all())(vivas(Q, w))]
                print('T3 n 2 pasos', L, 'palabras que obligan', r)
    print('segundos', round(time.time() - t, 1))
