"""Piezas comunes a TODOS los competidores: registro de datos, catalogo, evidencia de catalogo, planificador y alarma.
Nadie gana por planificar mejor: el agente y los rivales usan este mismo archivo."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'comun'))
import numpy as np
from numba import njit
from mundo import LEYES, RUIDOS, M, K, A
NS = K ** M; POT = K ** np.arange(M - 1, -1, -1)
S = np.stack(np.unravel_index(np.arange(NS), (K,) * M), 1).astype(np.int64)      # todos los estados
idx = lambda s: int(np.dot(s, POT))
def _cat():
    V = np.zeros((len(LEYES), NS), np.int8)
    for q, (o, i, j, c) in enumerate(LEYES):
        if o == 'lin': v = i * S[:, j]
        elif o == 'cte': v = np.zeros(NS, int)
        else:
            x, y = S[:, i], S[:, j]; v = {'suma': x + y, 'resta': x - y, 'max': np.maximum(x, y), 'min': np.minimum(x, y), 'prod': x * y}[o]
        V[q] = (v + c) % K
    return V
CAT = _cat(); NL = len(LEYES); LN = math.log(NL)
EPS = np.array(RUIDOS); QE = np.minimum(1 - EPS * (K - 1) / K, 1 - 1e-4)          # prob. de ver el valor limpio
LQ, LF = np.log(QE), np.log((1 - QE) / (K - 1))
def lse(x, ax=None):
    m = np.max(x, axis=ax, keepdims=True); r = m + np.log(np.sum(np.exp(x - m), axis=ax, keepdims=True))
    return float(r.squeeze()) if ax is None else np.squeeze(r, axis=ax)
_lf = np.array([math.lgamma(n + 1) for n in range(2000)])
# desajuste libre: la mejor ley del catalogo falla a una tasa cualquiera entre el 15 y el 90 %
_TASA = np.linspace(.15, .9, 26)
def ev_libre(n, k): return lse(k * np.log(1 - _TASA) + (n - k) * np.log(_TASA / (K - 1))) - math.log(len(_TASA)) - LN

class Datos:
    "todo lo visto en un mundo, con el pasado visible de cada paso"
    def __init__(self): self.f = []; self.ep = -1; self.corta()
    def corta(self, s=None): self.ep += 1; self.t = 0; self.prev = -1; self.pa = -1; self.cta = [0] * A
    def mete(self, s, a, s2):
        s, s2 = idx(s), idx(s2); self.f.append((self.ep, self.t, s, a, s2, self.prev, self.pa, *self.cta))
        self.t += 1; self.prev = s; self.pa = a; self.cta[a] += 1
    def de(self, a):
        F = np.array([x for x in self.f if x[3] == a], np.int64).reshape(-1, 7 + A); return F

@njit(cache=True)
def _valores(V, meta, H, W, N, nk, CN, gam):
    "V[h,c,s]: prob. (descontada) de cumplir el objetivo en h pasos. W[a,c,s,k] prob. del k-esimo vecino N[a,s,k]"
    nA, nc, nS = W.shape[0], W.shape[1], W.shape[2]
    for c in range(nc):
        for s in range(nS): V[0, c, s] = meta[s]
    for h in range(1, H + 1):
        for c in range(nc):
            for s in range(nS):
                if meta[s] > 0: V[h, c, s] = 1.; continue
                m = 0.
                for a in range(nA):
                    q = 0.; c2 = CN[a, c, s]
                    for k in range(nk[a]):
                        w = W[a, c, s, k]
                        if w > 1e-5: q += w * V[h - 1, c2, N[a, s, k]]
                    if q > m: m = q
                V[h, c, s] = m * gam
class Plan:
    """modelo: P[a] = {variable: matriz (nc, 3125, 5) con la prob. del valor LIMPIO}; eps; CN[a,c,s] = contexto siguiente"""
    def __init__(self, P, eps, nc=1, CN=None, gam=.97):
        kk = [min(3, len(P[a])) for a in range(A)]; mk = K ** max(kk + [0]); self.nc = nc
        self.W = np.zeros((A, nc, NS, mk), np.float32); self.N = np.zeros((A, NS, mk), np.int32); self.nk = np.array([K ** q for q in kk]); self.gam = gam
        self.CN = np.zeros((A, nc, NS), np.int32) if CN is None else CN.astype(np.int32)
        for a in range(A):
            vs = sorted(P[a], key=lambda i: float(P[a][i].max(-1).mean()))[:3]; w = np.ones((nc, NS, 1), np.float32); base = np.arange(NS)
            for i in P[a]:
                if i not in vs: base = base + (P[a][i][0].argmax(-1) - S[:, i]) * POT[i]        # mas de 3 variables: la mas segura va fija
            n = base[:, None]
            for i in vs:
                p = (1 - eps) * np.broadcast_to(P[a][i], (nc, NS, K)) + eps / K
                w = (w[..., None] * p[:, :, None, :]).reshape(nc, NS, -1); n = (n[..., None] + ((np.arange(K)[None] - S[:, i:i + 1]) * POT[i])[:, None, :]).reshape(NS, -1)
            self.W[a, :, :, :w.shape[2]] = w; self.N[a, :, :n.shape[1]] = n
        self.obj = None
    def valores(self, obj, H):
        if self.obj != (obj, H) and not (self.obj and self.obj[0] == obj and self.obj[1] >= H):
            g = np.ones(NS, bool)
            for i, v in obj: g &= S[:, i] == v
            self.V = np.zeros((H + 1, self.nc, NS), np.float32); _valores(self.V, g.astype(np.float32), H, self.W, self.N, self.nk, self.CN, self.gam); self.obj = (obj, H)
        return self.V
    def q(self, s, obj, H, b=None):
        "valor de cada accion en el estado s, con b = creencia sobre el contexto"
        V = self.valores(obj, H)[H - 1]; s = idx(s); b = np.ones(1) if b is None else b
        return np.array([sum(b[c] * float(self.W[a, c, s, :self.nk[a]] @ V[self.CN[a, c, s], self.N[a, s, :self.nk[a]]]) for c in range(self.nc) if b[c] > 1e-4) for a in range(A)])

def tocadas(F):
    "variables que alguna vez cambiaron con esta accion"
    return [i for i in range(M) if len(F) and (S[F[:, 2], i] != S[F[:, 4], i]).any()]
class Catalogo:
    "evidencia de catalogo de un objetivo (accion, variable): aciertos de cada ley"
    def __init__(self, F, i, lp=None):
        self.n = len(F); self.y = S[F[:, 4], i]; self.k = (CAT[:, F[:, 2]] == self.y[None]).sum(1); lp = np.full(NL, -LN) if lp is None else lp
        self.L = lp[None] + self.k[None] * LQ[:, None] + (self.n - self.k[None]) * LF[:, None]       # (ruido, ley)
        self.ev = lse(self.L, 1); self.kmax = int(self.k.max()); self.libre = ev_libre(self.n, self.kmax)
    def dist(self, we):
        w = np.exp(self.L - self.ev[:, None]); w = (we[:, None] * w).sum(0); P = np.zeros((NS, K))
        for l in np.flatnonzero(w > 1e-4): P[np.arange(NS), CAT[l]] += w[l]
        return P / P.sum(1, keepdims=True)
def sospecha(C, rho=.03, extra=None):
    """C: {(a,i): Catalogo}. Devuelve (log-razon 'no es del catalogo' por objetivo, creencia sobre el ruido). El ruido es comun a todo el mundo.
    extra: {(a,i): vector por ruido} con la evidencia de explicaciones ajenas concretas"""
    q = list(C)
    if not q: return {}, np.ones(len(EPS)) / len(EPS)
    aj = {t: np.full(len(EPS), C[t].libre) if not extra or t not in extra else np.logaddexp(C[t].libre, extra[t]) - math.log(2) for t in q}
    m0 = {t: C[t].ev + math.log(1 - rho) for t in q}; m1 = {t: aj[t] + math.log(rho) for t in q}; tot = {t: np.logaddexp(m0[t], m1[t]) for t in q}
    suma = sum(tot.values()); r = {t: lse(suma - tot[t] + m1[t]) - lse(suma - tot[t] + m0[t]) for t in q}; w = np.exp(suma - lse(suma))
    return r, w
