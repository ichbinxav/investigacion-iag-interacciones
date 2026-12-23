"""Censo de gemelos: cuantos estados tiene un mundo, contando coincidencias, sin modelarlo.
Se eligen m pasados al azar y UN futuro w. Cada pasado se vive dos veces y tras cada vez se juega w. Y[i][r] = lo que se vio durante w.
 R = P(las dos vidas del mismo pasado coinciden)        Q = P(dos pasados distintos coinciden en las dos vidas a la vez)
 TEOREMA: R^2/Q <= rango predictivo <= numero de estados ocultos, con ruido y azar cualesquiera."""
import math
import numpy as np
from functools import lru_cache
from scipy.stats import beta
def cuenta(Z):
    c = {}
    for z in Z: c[z] = c.get(z, 0) + 1
    return sum(v * (v - 1) // 2 for v in c.values())
@lru_cache(None)
def _tabla(m):
    "para cada celda de Q y cada lambda: K tal que ln P(X<=x) <= lam*x - K, valido en toda la celda. Rejilla redondeada hacia el lado seguro"
    q = np.concatenate([[0.], np.geomspace(1e-5, 1., 700)]); lam = np.geomspace(.003, 12., 45); N = np.arange(m + 1); lb = np.array([math.lgamma(m + 1) - math.lgamma(k + 1) - math.lgamma(m - k + 1) for k in N]); par = N * (N - 1) / 2
    with np.errstate(divide='ignore', invalid='ignore'): B = np.exp(lb + np.where(N > 0, N * np.log(q[:, None]), 0.) + np.where(m - N > 0, (m - N) * np.log1p(-q[:, None]), 0.))
    B = np.nan_to_num(B); f = -np.log(np.clip(B @ np.exp(-lam[None, :] * par[:, None]), 1e-300, 1.))      # -ln E exp(-lam C(N,2)), creciente en q
    k = np.empty((len(q) - 1, len(lam))); k[1:] = f[1:-1] / q[2:, None] ** 2
    # primer tramo [0,1e-5]: 1-E >= (1-e^-lam) P(N>=2) >= (1-e^-lam) C(m,2) q^2 (1-q)^(m-2)
    k[0] = (1 - np.exp(-lam)) * m * (m - 1) / 2 * (1 - 1e-5) ** (m - 2)
    k = np.minimum.accumulate(k, 0); C = np.geomspace(1e-6, 1., 500); i = np.minimum(np.searchsorted(q, np.sqrt(C[1:]), 'left'), len(k)) - 1
    return C, lam, k[i] * C[:-1, None]
def techo_Q(m, x, delta):
    "cota superior de Q con confianza 1-delta si se vieron x parejas coincidentes entre m pasados"
    C, lam, K = _tabla(m); mal = np.nonzero((lam * x - K).min(1) > math.log(delta))[0]; return float(C[mal[-1] + 1]) if len(mal) else float(C[0])
def suelo_p(a, m, delta): return 0. if a == 0 else float(beta.ppf(delta, a, m - a + 1))
def censo(Y, cortes, delta=.05):
    "Y[i] = (vida1, vida2), tuplas de salidas durante w. Devuelve (estados certificados, estimacion)"
    m = len(Y); d = delta / (2 * len(cortes)); best = (1, 1., None); est = []
    for k in cortes:
        a = sum(y[0][:k] == y[1][:k] for y in Y); X = cuenta([(y[0][:k], y[1][:k]) for y in Y]); c = suelo_p(a, m, d) ** 2 / techo_Q(m, X, d); c = max(1, math.ceil(c - 1e-9)); est.append((X, (a / m) ** 2 / max(X, .5) * m * (m - 1) / 2))
        if c > best[0]: best = (c, 0, k)
    e = [v for X, v in est if X >= 5] or [est[0][1]]      # estimacion: el futuro mas largo que aun junta 5 parejas
    return best[0], max(1., e[-1]), best[2]
@lru_cache(None)
def certifica_sin_ruido(m, D, delta=.05, tope=5000):
    "mundo sin azar: mayor n con P(ver >= D distintos en m sorteos entre n iguales) <= delta, mas 1"
    n = D
    while n < tope:
        p = np.zeros(m + 2); p[0] = 1.
        for _ in range(m): p[1:] = p[1:] * np.arange(1, m + 2) / n + p[:-1] * np.clip(1 - np.arange(m + 1) / n, 0, 1); p[0] = 0.
        if p[D:].sum() > delta: return n
        n += 1
    return n
# ---------- mundos de prueba
class Maq:
    "maquina de Moore al azar con ruido de salida: con prob. e se ve un simbolo cualquiera"
    def __init__(s, n, A, O, e, r):
        s.n, s.A, s.O, s.e, s.r = n, A, O, e, r; s.T = r.integers(0, n, (n, A)); s.o = r.integers(0, O, n)
        for i in range(min(n, O)): s.o[i] = i
    def reset(s): s.z = 0; return s._ve()
    def _ve(s): return int(s.r.integers(s.O)) if s.r.random() < s.e else int(s.o[s.z])
    def step(s, u): s.z = int(s.T[s.z, u]); return s._ve()
    def verdad(s, t, w):
        "(clases de estados distinguibles por w con noise 0, 1/suma p^2 de esas clases) tras t pasos al azar"
        p = np.zeros(s.n); p[0] = 1.
        for _ in range(t):
            q = np.zeros(s.n)
            for a in range(s.A): np.add.at(q, s.T[:, a], p / s.A)
            p = q
        c = {}
        for z in range(s.n):
            x = z; y = []
            for a in w: x = s.T[x, a]; y.append(s.o[x])
            if p[z] > 0: c[tuple(y)] = c.get(tuple(y), 0) + p[z]
        return len(c), 1 / sum(v * v for v in c.values())
def vive(mundo, past, w):
    o = [mundo.reset()]
    for u in past: o.append(mundo.step(u))
    return o, tuple(mundo.step(u) for u in w)
def recoge(mundo, A, m, t, k, r):
    w = tuple(int(x) for x in r.integers(0, A, k)); Y = []; H = []
    for _ in range(m):
        p = tuple(int(x) for x in r.integers(0, A, t)); a = [vive(mundo, p, w) for _ in range(2)]; Y.append((a[0][1], a[1][1])); H += [(p + w, o + list(y)) for o, y in a]
    return w, Y, H
