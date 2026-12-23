"""Lo que el agente puede imaginar: funciones de lo visible, contextos con memoria y puertas entre dos leyes."""
import os, sys, itertools as it
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'piezas'))
import numpy as np
from base import *
# ---------- biblioteca de funciones visibles (valor mod K en los 3125 estados)
def _bib():
    N, V = [], []
    def m(n, v): N.append(n); V.append(np.asarray(v) % K)
    for c in it.product(range(K), repeat=M):
        if sum(q > 0 for q in c) >= 2: m(('lineal', c), S @ np.array(c))
    op = {'+': lambda x, y: x + y, '-': lambda x, y: x - y, 'max': np.maximum, 'min': np.minimum, '*': lambda x, y: x * y}
    for x, y in it.permutations(range(M), 2):
        for p in op:
            if p != '-' and x > y: continue
            u = op[p](S[:, x], S[:, y]) % K
            for z in range(M):
                if z in (x, y): continue
                for q in op:
                    m((q, (p, x, y), z), op[q](u, S[:, z]))
                    if q == '-': continue
                    if q in ('max', 'min', '*'): m((q, (p, x, y), z, 'doble'), op[q](u, 2 * S[:, z] % K))
        d = S[:, x] - S[:, y]; m(('mayor', x, y), d > 0)
        for c in range(1, K): m(('cuad', x, y, c), S[:, x] ** 2 + c * S[:, y]); m(('coef*', x, y, c), S[:, x] * S[:, y] + c * S[:, x])
        for c in (1, 2):
            if x < y: m(('cuad2', x, y, c), S[:, x] ** 2 + c * S[:, y] ** 2)
        if x < y: m(('dist', x, y), abs(d)); m(('igual', x, y), d == 0); m(('suma//2', x, y), (S[:, x] + S[:, y]) // 2)
    for k in (3, 4, 5):
        for v in it.combinations(range(M), k):
            O = np.sort(S[:, v], 1); m(('mediana', v), O[:, k // 2]); m(('max', v), O[:, -1]); m(('min', v), O[:, 0]); m(('rango', v), O[:, -1] - O[:, 0]); m(('segundo', v), O[:, -2])
            m(('distintos', v), (np.diff(O, axis=1) > 0).sum(1)); m(('argmax', v), S[:, v].argmax(1)); m(('argmin', v), S[:, v].argmin(1)); m(('media', v), S[:, v].sum(1) // k)
            for q in range(K): m(('cuenta', v, q), (S[:, v] == q).sum(1)); m(('cuenta>=', v, q), (S[:, v] >= q).sum(1)) if q > 1 else None
    for x in range(M):
        m(('var', x), S[:, x])
        for c in range(K):
            m(('apunta', x, c), S[np.arange(NS), (S[:, x] + c) % M])
            for y in range(M): m(('apunta+', x, c, y), S[np.arange(NS), (S[:, x] + c) % M] + S[:, y])
    for x, y in it.combinations(range(M), 2):
        X, Y = S[:, x], S[:, y]; m(('xor', x, y), X ^ Y); m(('y', x, y), X & Y); m(('o', x, y), X | Y); m(('prod//2', x, y), X * Y // 2)
        for q in (2, 3, 4): m(('suma%', x, y, q), (X + Y) % q); m(('prod%', x, y, q), (X * Y) % q)
    for x, y in it.permutations(range(M), 2):
        X, Y = S[:, x], S[:, y]; m(('mitad+', x, y), X // 2 + Y); m(('mitad*', x, y), X // 2 * Y); m(('par+', x, y), X % 2 + Y); m(('pot', x, y), (X ** Y))
    V = np.array(V, np.int8); _, u = np.unique(V, axis=0, return_index=True); u = np.sort(u); return [N[i] for i in u], V[u]
BN, BV = _bib()
# ---------- contextos: resumen finito del pasado de un episodio. fila cruda: ep,t,s,a,s2,prev,prev2,pa,cta(6),par(25)
CTA, PAR = 8, 8 + A; SUM = PAR + M * K; MXH = SUM + M; MNH = MXH + M; VIS = MNH + M; TUL = VIS + M * K; REG = TUL + A; INI = REG + A; ANCHO = INI + 1
MAY = (S[:, :, None] >= np.arange(K)).reshape(NS, -1)
UH = (S[:, :, None] == np.arange(K)).reshape(NS, -1).astype(np.int64)                                 # x==v de cada estado
class Hist:
    def __init__(self): self.f = []; self.ep = -1; self.n = np.zeros(A, int); self.corta()
    def corta(self): self.ep += 1; self.t = 0; self.prev = self.prev2 = self.pa = -1; self.cta = np.zeros(A, int); self.par = np.zeros(M * K, int); self.sum = np.zeros(M, int); self.mx = np.full(M, -1); self.mn = np.full(M, K); self.vis = np.zeros(M * K, int); self.tul = np.full(A, -1); self.reg = np.full(A, -1); self.s0 = -1
    def cruda(self, s): return np.array([[self.ep, self.t, s, -1, -1, self.prev, self.prev2, self.pa, *self.cta, *self.par, *self.sum, *self.mx, *self.mn, *self.vis, *self.tul, *self.reg, self.s0]], np.int64)
    def mete(self, s, a, s2):
        r = self.cruda(s)[0]; r[3] = a; r[4] = s2; self.f.append(r); self.n[a] += 1
        self.mx = np.maximum(self.mx, S[s]); self.mn = np.minimum(self.mn, S[s]); self.vis = self.vis | UH[s]; self.tul[a] = self.t; self.reg[a] = s; self.s0 = s if self.s0 < 0 else self.s0
        self.t += 1; self.prev2 = self.prev; self.prev = s; self.pa = a; self.cta[a] += 1; self.par ^= UH[s]; self.sum = (self.sum + S[s]) % K
    def todo(self): return np.array(self.f, np.int64).reshape(-1, ANCHO)
class Ctx:
    "n valores; val(filas) -> valor; sig(a) -> matriz (n, 3125) con el valor siguiente"
    def __init__(self, clave, n, val, sig, ini=0): self.clave, self.n, self.val, self.sig, self.ini = clave, n, val, sig, ini
def _ctxs():
    C = {}; uno = np.ones((1, NS), int)
    def p(k, n, val, sig, ini=0): C[k] = Ctx(k, n, val, sig, ini)
    for P in range(2, 6): p(('paso%', P), P, lambda F, P=P: F[:, 1] % P, lambda a, P=P: ((np.arange(P) + 1) % P)[:, None] * uno)
    p(('paso>=',), 8, lambda F: np.minimum(F[:, 1], 7), lambda a: np.minimum(np.arange(8) + 1, 7)[:, None] * uno)
    for b in range(A):
        for P in (2, 3, 5): p(('veces%', b, P), P, lambda F, b=b, P=P: F[:, CTA + b] % P, lambda a, b=b, P=P: ((np.arange(P) + (a == b)) % P)[:, None] * uno)
        p(('veces>=', b), 4, lambda F, b=b: np.minimum(F[:, CTA + b], 3), lambda a, b=b: np.minimum(np.arange(4) + (a == b), 3)[:, None] * uno)
    p(('previa',), A + 1, lambda F: F[:, 7] + 1, lambda a: np.full((A + 1, NS), a + 1))
    for x in range(M):
        p(('suma', x), K, lambda F, x=x: F[:, SUM + x], lambda a, x=x: (np.arange(K)[:, None] + S[:, x][None]) % K)
        p(('antes', x), K + 1, lambda F, x=x: np.where(F[:, 5] < 0, K, S[np.maximum(F[:, 5], 0), x]), lambda a, x=x: np.broadcast_to(S[:, x], (K + 1, NS)), K)
        p(('antes2', x), (K + 1) ** 2, lambda F, x=x: np.where(F[:, 5] < 0, K, S[np.maximum(F[:, 5], 0), x]) + (K + 1) * np.where(F[:, 6] < 0, K, S[np.maximum(F[:, 6], 0), x]),
          lambda a, x=x: S[:, x][None] + (K + 1) * (np.arange((K + 1) ** 2) % (K + 1))[:, None], (K + 1) ** 2 - 1)
        for v in range(K): p(('paridad', x, v), 2, lambda F, q=x * K + v: F[:, PAR + q], lambda a, q=x * K + v: np.arange(2)[:, None] ^ UH[:, q][None])
    for x, y in it.combinations(range(M), 2):
        p(('antes', x, y), K * K + 1, lambda F, x=x, y=y: np.where(F[:, 5] < 0, K * K, S[np.maximum(F[:, 5], 0), x] * K + S[np.maximum(F[:, 5], 0), y]), lambda a, x=x, y=y: np.broadcast_to(S[:, x] * K + S[:, y], (K * K + 1, NS)), K * K)
    c6 = np.arange(K + 1)[:, None]; de = lambda F, q, x: np.where(F[:, q] < 0, K, S[np.maximum(F[:, q], 0), x])
    for x in range(M):
        p(('maxh', x), K + 1, lambda F, x=x: np.where(F[:, MXH + x] < 0, K, F[:, MXH + x]), lambda a, x=x: np.where(c6 == K, S[:, x][None], np.maximum(c6, S[:, x][None])), K)
        p(('minh', x), K + 1, lambda F, x=x: F[:, MNH + x], lambda a, x=x: np.minimum(c6, S[:, x][None]), K)
        p(('inicial', x), K + 1, lambda F, x=x: de(F, INI, x), lambda a, x=x: np.where(c6 == K, S[:, x][None], c6), K)
        for v in range(K): p(('visto', x, v), 2, lambda F, q=x * K + v: F[:, VIS + q], lambda a, q=x * K + v: np.arange(2)[:, None] | UH[:, q][None])
        for b in range(A): p(('registro', b, x), K + 1, lambda F, b=b, x=x: de(F, REG + b, x), lambda a, b=b, x=x: np.broadcast_to(S[:, x][None], (K + 1, NS)) if a == b else c6 * uno, K)
    for b in range(A):
        p(('hace', b), 5, lambda F, b=b: np.where(F[:, TUL + b] < 0, 4, np.minimum(F[:, 1] - F[:, TUL + b] - 1, 3)), lambda a, b=b: (np.zeros(5, int) if a == b else np.array([1, 2, 3, 3, 4]))[:, None] * uno, 4)
        for d in range(A):
            if d != b: p(('ultima', b, d), 2, lambda F, b=b, d=d: (F[:, TUL + b] > F[:, TUL + d]).astype(int), lambda a, b=b, d=d: (np.full(2, 1) if a == b else np.full(2, 0) if a == d else np.arange(2))[:, None] * uno)
    p(('modo',), 2, lambda F: np.zeros(len(F), int), lambda a: np.arange(2)[:, None] * uno)
    return C
CTX = _ctxs()
OCULTOS = [('modo',), ('paso%', 2)] + [('veces%', b, 2) for b in range(A)] + [('paridad', x, v) for x in range(M) for v in range(K)]       # con arranque desconocido
# ---------- puertas: (clave del contexto o None, tabla (n_ctx, 3125) -> rama)
def _puertas():
    G = []; part = [q for k in (1, 2) for q in it.combinations(range(K), k)]
    def g(c, n, t): G.append((c, n, np.asarray(t, np.int8)))
    for x in range(M):
        for q in part: g(None, ('en', x, q), np.isin(S[:, x], q)[None])
    for x, y in it.combinations(range(M), 2): g(None, ('=', x, y), (S[:, x] == S[:, y])[None]); g(None, ('>', x, y), (S[:, x] > S[:, y])[None]); g(None, ('>=', x, y), (S[:, x] >= S[:, y])[None]); g(None, ('suma>=5', x, y), (S[:, x] + S[:, y] >= K)[None]); g(None, ('suma par', x, y), ((S[:, x] + S[:, y]) % 2)[None])
    nc = len(G); W = lambda n: np.arange(n)[:, None] * np.ones((1, NS), int)
    for P in range(2, 6):
        for r in range(P if P > 2 else 1): g(('paso%', P), ('paso', P, r), W(P) == r)
    for r in range(1, 8): g(('paso>=',), ('paso>=', r), W(8) >= r)
    for b in range(A):
        g(('veces%', b, 2), ('veces%2', b), W(2) == 0)
        for r in range(3): g(('veces%', b, 3), ('veces%3', b, r), W(3) == r)
        for r in range(1, 4): g(('veces>=', b), ('veces>=', b, r), W(4) >= r)
    for k in (1, 2, 3):
        for q in it.combinations(range(1, A + 1), k): g(('previa',), ('previa en', q), np.isin(W(A + 1), q))
    for x in range(M):
        for q in part: g(('antes', x), ('antes en', x, q), np.isin(W(K + 1), q))
        g(('antes', x), ('no cambio', x), W(K + 1) == S[:, x][None]); g(('antes', x), ('subio', x), W(K + 1) < S[:, x][None])
        for v in range(K): g(('paridad', x, v), ('paridad', x, v), W(2) == 0)
    for x in range(M):
        for r in range(1, K): g(('maxh', x), ('maxh>=', x, r), (W(K + 1) >= r) & (W(K + 1) < K)); g(('minh', x), ('minh<', x, r), W(K + 1) < r)
        for v in range(K): g(('visto', x, v), ('visto', x, v), W(2) == 1)
        for q in part: g(('inicial', x), ('inicial en', x, q), np.isin(W(K + 1), q))
        for b in range(A):
            for v in range(K): g(('registro', b, x), ('registro=', b, x, v), W(K + 1) == v)
            for v in range(1, K): g(('registro', b, x), ('registro>=', b, x, v), (W(K + 1) >= v) & (W(K + 1) < K))
    for b in range(A):
        for r in range(1, 4): g(('hace', b), ('hace<', b, r), W(5) < r)
        for d in range(A):
            if d != b: g(('ultima', b, d), ('ultima', b, d), W(2) == 1)
    return G, nc
PUERTAS, NVIS = _puertas()
if __name__ == '__main__': print('funciones', len(BN), 'contextos', len(CTX), 'puertas', len(PUERTAS), 'visibles', NVIS)
