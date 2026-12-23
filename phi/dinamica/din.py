"""Piezas comunes: sistema x' = a x + c x_previo + b g(x) + u + ruido, y seleccion exhaustiva por BIC."""
import numpy as np, numba as nb, itertools
np.seterr(all="ignore")
import warnings; warnings.filterwarnings("ignore")

@nb.njit
def g(k, x):
    if k == 0: return np.sin(x)
    if k == 1: return x-x**3/6                 # cubica con el mismo arranque que el seno
    if k == 2: return x/(1+x*x/6)              # racional con el mismo arranque que el seno
    if k == 3: return np.tanh(x)
    if k == 4: return abs(x)
    if k == 5: return np.cos(3*x)
    return x

@nb.njit
def simula(a, c, b, k, u, e, x0=0., x1=0.):
    """u, e de longitud n. Devuelve x de longitud n+2; x[t+2] = f(x[t+1], x[t]) + u[t] + e[t]"""
    n = len(u); x = np.empty(n+2); x[0] = x0; x[1] = x1
    for t in range(n): x[t+2] = a*x[t+1]+c*x[t]+b*g(k, x[t+1])+u[t]+e[t]
    return x

NOM = ["x", "previo", "sen", "x3", "x2", "u", "1"]
def biblio(x, u):
    p, q = x[1:-1], x[:-2]
    return np.stack([p, q, np.sin(p), p**3, p*p, u, np.ones_like(p)], 1), x[2:]

@nb.njit
def mgs_rss(R, y, m, orden):
    """RSS de y sobre las columnas de R marcadas en la mascara m (Gram-Schmidt doble)"""
    n = len(y); r = y.copy(); Q = np.empty((7, n)); k = 0
    for j in range(R.shape[1]):
        if not (m >> j) & 1: continue
        v = R[:, j].copy()
        for _ in range(2):
            for i in range(k): v -= (Q[i] @ v)*Q[i]
        nv = np.sqrt(v @ v)
        if nv < 1e-300: continue
        Q[k] = v/nv
        for _ in range(2): r -= (Q[k] @ r)*Q[k]
        k += 1
    return r @ r

@nb.njit
def todos_rss(R, y):
    out = np.empty(1 << R.shape[1])
    for m in range(len(out)): out[m] = mgs_rss(R, y, m, 0)
    return out

UNOS = np.array([bin(m).count("1") for m in range(128)])
def comprime(X, y):
    """QR de [X normalizada, y]: misma informacion en una matriz de 8x8"""
    esc = np.linalg.norm(X, axis=0)+1e-300
    R = np.linalg.qr(np.column_stack([X/esc, y]), mode="r")
    return np.ascontiguousarray(R[:, :-1]), R[:, -1].copy(), esc
def bic_exhaustivo(X, y, suelo=1e-30):
    n = len(y); R, z, esc = comprime(X, y); s = np.maximum(todos_rss(R, z)/n, suelo)
    b = n*np.log(s)+UNOS[:len(s)]*np.log(n)
    return int(np.argmin(b)), b, s
def omp_bic(X, y, suelo=1e-30, tope=6):
    """seleccion voraz: el termino mas correlacionado con el residuo, reajustar, parar por BIC"""
    n = len(y); R, z, esc = comprime(X, y); r = z.copy(); S = []; best = (n*np.log(max(z@z/n, suelo)), 0)
    for _ in range(min(tope, X.shape[1])):
        c = np.abs(R.T@r); c[S] = -1; S.append(int(np.argmax(c)))
        w = np.linalg.lstsq(R[:, S], z, rcond=None)[0]; r = z-R[:, S]@w
        b = n*np.log(max(r@r/n, suelo))+len(S)*np.log(n)
        if b < best[0]: best = (b, sum(1 << j for j in S))
    return best[1]
