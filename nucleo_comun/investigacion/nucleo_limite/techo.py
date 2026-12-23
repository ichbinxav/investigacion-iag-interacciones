"""Techo de ahorro: suelo certificado del coste de CUALQUIER politica de una clase, sin entrenar ninguna.
Entrada por caso i y paso t: coste acumulado G[i,t], fallo si se para F[i,t] y estado S[i,t] (entero; -1 = el caso ya acabo).
La clase son todas las politicas (tambien aleatorias) que deciden parar/seguir mirando solo el estado. Estados todos distintos = oraculo."""
import numpy as np
def kl(p, q): 
    p = np.clip(p, 0, 1); q = np.clip(q, 1e-15, 1 - 1e-15); a = p * np.log(p / q) if p > 0 else 0.; b = (1 - p) * np.log((1 - p) / (1 - q)) if p < 1 else 0.; return a + b
def abajo(p, c):                                   # menor q <= p con kl(p,q) <= c
    lo, hi = 0., p
    for _ in range(60): m = (lo + hi) / 2; lo, hi = (lo, m) if kl(p, m) <= c else (m, hi)
    return lo
def tope_fallos(a, c):                             # mayor p >= a con kl(p,a) <= c
    lo, hi = a, 1.
    for _ in range(60): m = (lo + hi) / 2; lo, hi = (m, hi) if kl(m, a) <= c else (lo, m)
    return hi
def lagrange(G, F, S, lam, W=None):
    """min en la clase de la media de G + lam F, para cada lam. W: pesos (por defecto 1/n). F puede ser [i,t,clase]: entonces tambien elige la respuesta."""
    n, T = G.shape; W = np.full(n, 1 / n) if W is None else W; F = F[:, :, None] if F.ndim == 2 else F; V = None; prev = None
    for t in range(T - 1, -1, -1):
        s = S[:, t]; i = np.flatnonzero(s >= 0)
        if not len(i): continue
        u, r = np.unique(s[i], return_inverse=True); k = len(u); g = np.bincount(r, W[i] * G[i, t], k)
        f = np.stack([np.bincount(r, W[i] * F[i, t, c], k) for c in range(F.shape[2])], 1).min(1)
        para = g[:, None] + f[:, None] * lam; fin = np.zeros(k, bool)
        if V is None: v = para
        else:
            # hijos: estados de t+1 repartidos entre sus padres; cada estado de t+1 debe tener un solo padre o los padres deben compartir valor (ver nota)
            sigue = np.zeros((k, len(lam))); vivo = np.zeros(k, bool); j = S[i, t + 1] >= 0; vivo[r[j]] = True
            sigue = hijos(S, W, i, r, k, t, V, u2)
            v = np.where(vivo[:, None], np.minimum(para, sigue), para)
        V, u2 = v, u
    return V.sum(0)
def hijos(S, W, i, r, k, t, V, u2):
    """Reparte el valor del estado hijo entre sus padres. Exacto solo si el estado recuerda el anterior (arbol): por eso se llama con estados-historia."""
    j = S[i, t + 1] >= 0; h = np.searchsorted(u2, S[i[j], t + 1]); par = np.full(len(u2), -1); par[h] = r[j]; assert (par[h] == r[j]).all(), 'el estado hijo tiene dos padres'
    out = np.zeros((k, V.shape[1])); np.add.at(out, par[par >= 0], V[par >= 0]); return out

import itertools
from math import lgamma
def simetrico(J, T, lam, libre=False):
    """Votos u otras lecturas de una urna: J[i,k] = cuantas veces sale la clase k en el caso i, orden al azar. Cada lectura cuesta 1 y al llegar a T
    el resto es gratis (coste truncado en T). Min de la clase 'decide mirando los recuentos' de coste + lam*fallo. Fallo: la clase dicha no es de las mas votadas."""
    q_ = J.shape[1]; nn = J.sum(1); gana = J == J.max(1, keepdims=True); I = np.eye(q_, dtype=int); assert nn.min() >= T
    niv = [np.array([np.bincount(c, minlength=q_) for c in itertools.combinations_with_replacement(range(q_), t)]) if t else np.zeros((1, q_), int) for t in range(T)]
    ids = [{tuple(x): j for j, x in enumerate(v.tolist())} for v in niv]; mx = nn.max() + 1; lf = np.array([lgamma(x + 1) for x in range(mx)])
    LC = np.array([[lf[x] - lf[c] - lf[x - c] if c <= x else -np.inf for c in range(T + 1)] for x in range(mx)]); V = None
    for t in range(T - 1, -1, -1):
        Z = niv[t]; w = np.zeros(len(Z)); fa = np.zeros((len(Z), q_)); tr = np.zeros((len(Z), q_))
        for h in range(0, len(J), 200):
            j = J[h:h + 200]; m = nn[h:h + 200]; p = np.exp(sum(LC[j[:, k]][:, Z[:, k]] for k in range(q_)) - LC[m, t][:, None])
            w += p.sum(0); fa += p.T @ (~gana[h:h + 200]); pq = p / (m - t)[:, None]; tr += pq.T @ j - pq.sum(0)[:, None] * Z
        fa = fa.min(1) if libre else fa[np.arange(len(Z)), Z.argmax(1)]; para = (t * w)[:, None] + fa[:, None] * lam
        if V is None: sig = np.repeat((T * w)[:, None], len(lam), 1)
        else:
            sig = np.zeros((len(Z), len(lam)))
            for k in range(q_): sig += np.clip(tr[:, k], 0, None)[:, None] * V[[ids[t + 1][tuple(x)] for x in (Z + I[k]).tolist()]]
        v = np.minimum(para, sig); V = v / np.maximum(w, 1e-300)[:, None]
    return v[0] / len(J)
