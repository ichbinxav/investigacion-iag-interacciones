"""Rivales clasicos con el mismo planificador, la misma contabilidad y la misma prueba de alarma que el agente.
modelo: catalogo | tablas (media bayesiana de tablas de hasta 3 variables) | bosque | mixto (catalogo y, si no encaja, tablas+bosque) ; pasado: anade el paso anterior."""
import os, sys, math, itertools as it
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'piezas'))
import numpy as np
from base import *
SUB = [s for k in range(4) for s in it.combinations(range(M), k)]
CEL = np.stack([sum((S[:, i] * K ** p for p, i in enumerate(s)), np.zeros(NS, int)) for s in SUB])
def tablas(F, i, alfa=.08):
    "media bayesiana de tablas (Dirichlet) sobre los 26 subconjuntos de hasta 3 variables. Devuelve (P, log evidencia)"
    y = S[F[:, 4], i]; L, T = [], []
    from scipy.special import gammaln
    for q, s in enumerate(SUB):
        c = np.zeros((K ** len(s), K)); np.add.at(c, (CEL[q][F[:, 2]], y), 1)
        L.append(float((gammaln(K * alfa) - gammaln(c.sum(1) + K * alfa)).sum() + (gammaln(c + alfa) - gammaln(alfa)).sum()) - math.log(4 * math.comb(M, len(s))))
        T.append((c + alfa) / (c + alfa).sum(1, keepdims=True))
    L = np.array(L); w = np.exp(L - lse(L)); P = np.zeros((NS, K))
    for q in np.flatnonzero(w > 1e-3): P += w[q] * T[q][CEL[q]]
    return P / P.sum(1, keepdims=True), lse(L)
UNO = np.concatenate([S, np.eye(K)[S].reshape(NS, -1)], 1).astype(np.float32)
LEY1 = CAT[::K].T.astype(np.float32)                                                    # valor de las 71 leyes base en cada estado
def rasgos(si, prev=None, pa=None, t=None, rico=False):
    X = [UNO[si]] + ([LEY1[si]] if rico else [])
    if prev is not None: X += [np.where((prev >= 0)[:, None], S[np.maximum(prev, 0)], -1), np.eye(A + 1)[pa + 1], (t % 2)[:, None], (t % 3)[:, None], np.minimum(t, 6)[:, None]]
    return np.concatenate(X, 1).astype(np.float32)
def bosque(F, i, semilla, pasado=False, arboles=40, rico=False):
    from sklearn.ensemble import ExtraTreesClassifier
    y = S[F[:, 4], i]; X = rasgos(F[:, 2], F[:, 5], F[:, 6], F[:, 1], rico) if pasado else rasgos(F[:, 2], rico=rico)
    b = ExtraTreesClassifier(arboles, max_features=.3 if rico else .6, random_state=semilla, n_jobs=1).fit(X, y)
    def p(X): z = np.zeros((len(X), K)); z[:, b.classes_] = b.predict_proba(X); return z
    return p
class Clasico:
    def __init__(self, semilla=0, modelo='mixto', pasado=False, reparto='sospecha', umbral=3., cada=12, usa=True, rico=False, **o):
        self.rico = rico
        self.r = np.random.default_rng([2, semilla]); self.__dict__.update(modelo=modelo, pasado=pasado, reparto=reparto, umbral=umbral, cada=cada, usa=usa); self.sem = semilla
    def nuevo_mundo(self, info): self.D = Datos(); self.P = None; self.viejo = 0; self.R = {}
    # ---------- explorar: reparto equilibrado y, si procede, mas pruebas donde el catalogo falla
    def explora(self, env):
        s = None; n = 0; peso = np.ones(A)
        while env.quedan() > 0:
            if s is None or self.D.t >= self.cada: s = env.reset(); self.D.corta(); continue
            c = np.bincount([x[3] for x in self.D.f], minlength=A) / peso; a = int(self.r.choice(np.flatnonzero(c <= c.min() + 1e-9)))
            s2 = env.step(a); self.D.mete(s, a, s2); s = s2; n += 1
            if self.reparto == 'sospecha' and self.modelo != 'catalogo' and n >= 90 and n % 30 == 0:
                R, _ = sospecha(self.cat()); peso = np.array([3. if max([R[t] for t in R if t[0] == a] + [-9]) > 0 else 1. for a in range(A)])
        self.ajusta()
    def cat(self): return {(a, i): Catalogo(F, i) for a in range(A) for F in [self.D.de(a)] for i in tocadas(F)}
    # ---------- modelo
    def ajusta(self):
        C = self.cat(); self.R, we = sospecha(C); self.eps = float(we @ EPS); self.P = {a: {} for a in range(A)}; self.B = {}
        for (a, i), c in C.items():
            F = self.D.de(a); r = self.R[a, i]; w = 1. if self.modelo == 'catalogo' else 0. if self.modelo in ('tablas', 'bosque') else 1 / (1 + math.exp(min(max(r, -50), 50)))
            P = np.zeros((NS, K))
            if w > 1e-3: P += w * c.dist(we)
            if w < 1 - 1e-3:
                q = []; pas = None
                if self.modelo in ('tablas', 'mixto'): q.append(tablas(F, i)[0])
                if self.modelo in ('bosque', 'mixto'): q.append(bosque(F, i, self.sem, rico=self.rico)(rasgos(np.arange(NS), rico=self.rico)))
                if self.pasado and len(F) > 8: self.B[a, i] = (1 - w, bosque(F, i, self.sem, True, rico=self.rico))
                P += (1 - w) * sum(q) / len(q)
            self.P[a][i] = P[None]
        self.plan = Plan(self.P, self.eps); self.viejo = len(self.D.f)
    def informe(self):
        d = {}
        for a in range(A):
            r = max([self.R[t] for t in self.R if t[0] == a] + [-99.]); d[a] = dict(estado='no_se' if not any(t[0] == a for t in self.R) else 'ajena' if r > self.umbral and self.modelo != 'catalogo' else 'catalogo', detalle='%.1f' % r)
        return d
    # ---------- usar
    def nuevo_episodio(self, s): self.D.corta()
    def ahora(self, s, a, i):
        p = self.P[a][i][0][idx(s)]
        if (a, i) in self.B:
            w, b = self.B[a, i]; D = self.D; p = (1 - w) * p + w * (.5 * p + .5 * b(rasgos(np.array([idx(s)]), np.array([D.prev]), np.array([D.pa]), np.array([D.t]), self.rico))[0])
        return p
    def predice(self, s, a): return [int(self.ahora(s, a, i).argmax()) if i in self.P[a] else int(s[i]) for i in range(M)]
    def observa(self, s, a, s2):
        self.D.mete(s, a, s2)
        if self.usa and len(self.D.f) - self.viejo >= 25: self.ajusta()
    def actua(self, s, obj, quedan):
        if not self.B: q = self.plan.q(s, obj, quedan)
        else:                                                                                         # primer paso con el pasado real, los siguientes sin el
            V = self.plan.valores(obj, quedan)[quedan - 1][0]; q = np.zeros(A); si = idx(s)
            for a in range(A):
                w = np.ones(1); n = np.array([si]); pr = {i: self.ahora(s, a, i) for i in self.P[a]}; vs = sorted(pr, key=lambda i: float(pr[i].max()))[:3]
                for i in pr:
                    if i not in vs: n = n + (int(pr[i].argmax()) - s[i]) * POT[i]                     # como en Plan: mas de 3 variables, las mas seguras van fijas
                for i in vs:
                    p = (1 - self.eps) * pr[i] + self.eps / K; w = np.outer(w, p).ravel(); n = (n[:, None] + (np.arange(K) - s[i]) * POT[i]).ravel()
                q[a] = w @ V[n]
        m = np.flatnonzero(q >= q.max() - 1e-9); return int(self.r.choice(m))
    def fin_mundo(self): pass
