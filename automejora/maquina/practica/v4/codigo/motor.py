"""MOTOR comun de la prueba de automejora. Mismo lenguaje y misma busqueda para todas las maquinas; solo cambia lo que conservan:
 nueva | memoria | inventora | compresor | referencia
Una PIEZA es una tabla K^n con la verosimilitud acumulada de cada valor en cada casilla: varios mundos la van completando.
Lenguaje, para una variable y tocada por una accion (u,w: leyes de U = catalogo + variables previas + piezas aplicadas; b: las del catalogo y previas):
  c   y = u + c                                  g   y = G(u, b) + c      G: + - (b-u) * max min, o una pieza de 2 huecos
  i   y = u+c si condicion, si no u'+c'           n   y = G(TABLA NUEVA(args), b) + c     ni  tabla nueva en una rama
  ap  y = s[u + c]  (el resultado dice que variable mirar)   nap  y = s[TABLA NUEVA]
  nci una TABLA NUEVA de dos valores decide entre dos leyes   n3u  TABLA NUEVA de tres huecos con uno ocupado por otra ley o el pasado
Solo para quien puede usar piezas dentro de otras leyes: gg = G(pieza, pieza), pt = pieza dentro de otra pieza, app = s[pieza + c]
Todo se puntua exacto con productos de matrices. Las casillas nuevas se integran (evidencia), no se ajustan."""
import os, sys, math, itertools as it
import numpy as np
from numba import njit
np.seterr(all='ignore')
K, M, A = 5, 5, 6; EPS = np.array([.004, .05, .10, .15]); L5 = math.log(.2)
def lse(x, ax=None):
    m = np.max(x, axis=ax, keepdims=True); m = np.where(np.isfinite(m), m, 0); r = m + np.log(np.exp(x - m).sum(axis=ax, keepdims=True)); return float(r.squeeze()) if ax is None else np.squeeze(r, ax)
def llr(e): return math.log(1 - e * .8), math.log(e / K)                                            # ver el valor limpio, ver otro
BAS = [('lin', a, j) for j in range(M) for a in range(1, K)] + [(o, i, j) for i, j in it.combinations(range(M), 2) for o in ('+', '-', 'max', 'min', '*')] + [('0', 0, 0)]
BIN = {'+': lambda x, y: (x + y) % K, '-': lambda x, y: (x - y) % K, '*': lambda x, y: x * y % K, 'max': np.maximum, 'min': np.minimum}
def _gg():
    "matrices G[v,w] = valor. Las que suman solo necesitan un desplazamiento; * max min cambian segun donde se ponga"
    v, w = np.meshgrid(np.arange(K), np.arange(K), indexing='ij'); L, lp, nu = [], [], []
    for f in (lambda x, y: x + y, lambda x, y: x - y, lambda x, y: y - x):
        for q in range(K): L.append((f(v, w) + q) % K); lp.append(-math.log(6 * K)); nu.append(q == 0 and (f(1, 0) == 1))
    for f in (BIN['*'], np.maximum, np.minimum):
        for a in range(K):
            for b in range(K): L.append(f((v + a) % K, (w + b) % K) % K); lp.append(-math.log(6 * 29)); nu.append(a == 0)
        for q in range(1, K): L.append((f(v, w) + q) % K); lp.append(-math.log(6 * 29)); nu.append(True)
    return np.array(L), np.array(lp), np.flatnonzero(nu)
GG, LG, GN = _gg(); GP = np.array([k for k in range(len(GG)) if k < 10 or (k >= 15 and ((k - 15) % 29 in (0, 25, 26, 27, 28)))]); GK = np.stack([GG[GN] == y for y in range(5)], -1).astype(np.int8)                                                                                   # GN: las que hacen falta con una tabla nueva dentro
PERM = {n: np.array(list(it.permutations(range(M), n))) for n in (1, 2, 3, 4)}; COM = {n: np.array(list(it.combinations(range(M), n))) for n in (1, 2, 3)}
CP = dict(pieza=2, gp=3, pg=3, pt=3, app=2, ip=3)                                                    # leyes con UNA pieza conocida dentro: se completa con lo que se ve en el mundo
NB = len(BAS) + M                                                                                    # catalogo + variables previas
def base_vals(X):
    s, p = X[:, :5], X[:, 5:10]; o = []
    for q, a, b in BAS: o.append(a * s[:, b] % K if q == 'lin' else 0 * s[:, 0] if q == '0' else BIN[q](s[:, a], s[:, b]))
    return np.stack(o + [p[:, j] for j in range(M)]).astype(np.int8)                                 # 5 = no se sabe
CON = [('>=', x, t) for x in range(2 * M) for t in range(1, K)] + [('==', x, t) for x in range(M) for t in range(K)] + [('xx', x, y) for x, y in it.combinations(range(M), 2)] + [('pa', b, 0) for b in range(A)] + [('t', q, r) for q in (2, 3) for r in range(q - 1)]
def cond_vals(X): return np.stack([(X[:, x] >= t) & (X[:, x] < 5) if q == '>=' else X[:, x] == t if q == '==' else X[:, x] == X[:, t] if q == 'xx' else X[:, 10] == x if q == 'pa' else X[:, 11] % x == t for q, x, t in CON]).astype(np.float32)
TCON = np.array([dict([('>=', 0), ('==', 1), ('xx', 2), ('pa', 3), ('t', 4)])[q] + 5 * (q == '>=' and x >= M) for q, x, _ in CON]); TBAS = np.array([0 if q[0] == 'lin' else 1 if q[0] != '0' else 2 for q in BAS] + [3] * M)
def previo(T, c):
    "reparto por tipos: de partida, uniforme; con recuentos, como si ya hubiera visto doce"
    n = np.bincount(T); w = 12 * n / len(T) + np.array([c.get(k, 0.) for k in range(len(n))]); return np.log(np.where(n > 0, w / w.sum() / np.maximum(n, 1), 1))[T]
FAM = ['cat', 'pieza', 'gb', 'gp', 'pg', 'ib', 'ip', 'ci', 'n2', 'n2g', 'n2u', 'n3', 'n3g', 'ni', 'ap', 'nap', 'app', 'gg', 'pt', 'nci', 'n3u']
W0 = dict(cat=.6, pieza=.06, gb=.05, gp=.03, pg=.03, ib=.04, ip=.03, ci=.01, n2=.03, n2g=.03, n2u=.02, n3=.02, n3g=.01, ni=.03, ap=.01, nap=.01, app=.01, gg=.01, pt=.01, nci=.01, n3u=.01)
def altos(f, k, d):
    "los k mayores entre los que quedan a menos de d del maximo"
    q = np.flatnonzero(f >= f.max() - d); return q if len(q) <= k else q[np.argpartition(-f[q], k - 1)[:k]]
@njit(cache=True)
def _evM(ma, cel, nc, lh, lm):
    "evidencia de una tabla cuyo valor v explica el dato t si ma[t, v]"
    n = len(cel); d = lh - lm; C = np.zeros((nc, 5), np.int64); N = np.zeros(nc, np.int64); r = 0.
    for t in range(n):
        N[cel[t]] += 1
        for v in range(5): C[cel[t], v] += ma[t, v]
    for k in range(nc):
        if N[k]:
            m = C[k].max(); z = 0.
            for v in range(5): z += np.exp(-d * (m - C[k, v]))
            r += N[k] * lm + m * d + np.log(z / 5)
    return r
@njit(cache=True)
def _evG(gk, b, y, cel, nc, lh, lm, l5):
    "evidencia de y = G(TABLA[celda], b): cada casilla de la tabla se integra. Devuelve (G, b)"
    nq, nb, n = gk.shape[0], b.shape[0], len(y); d = lh - lm; ex = np.exp(-d * np.arange(n + 1)); R = np.zeros((nq, nb)); C = np.zeros((nc, 5), np.int64); N = np.zeros(nc, np.int64)
    for j in range(nb):
        for q in range(nq):
            C[:] = 0; N[:] = 0; r = 0.
            for t in range(n):
                w = b[j, t]
                if w == 5: r += l5; continue
                k = cel[t]; N[k] += 1
                for v in range(5): C[k, v] += gk[q, v, w, y[t]]
            for k in range(nc):
                if N[k] == 0: continue
                m = 0
                for v in range(5): m = max(m, C[k, v])
                z = 0.
                for v in range(5): z += ex[m - C[k, v]]
                r += N[k] * lm + m * d + np.log(z / 5)
            R[q, j] = r
    return R
ID1 = np.repeat(np.eye(5, dtype=np.int8)[None, :, None, :], 5, 2)                                      # y = tabla, sin nada mas: gk[0,v,w,y] = (v==y)
def _alt(n):
    g = np.array(list(it.product(range(K), repeat=n))); o = [0 * g[:, 0]]
    for q in it.product(range(K), repeat=n):
        if sum(x > 0 for x in q) in (1, 2): o.append(g @ np.array(q) % K)
    for i, j in it.combinations(range(n), 2): o += [BIN[f](g[:, i], g[:, j]) % K for f in ('*', 'max', 'min')]
    return np.array(o)
PERI = {n: np.array([np.arange(K ** n).reshape((K,) * n).transpose(p).ravel() for p in it.permutations(range(n))]) for n in (2, 3, 4)}
ALT = {2: _alt(2), 3: _alt(3), 4: np.zeros((1, 625), int)}
@njit(cache=True)
def _enc(a, b, PI, F, pr, sgs):
    "mejor encaje de b sobre a: (log evidencia conjunta, signo, permutacion, disfraz, desplazamiento)"
    nc = a.shape[0]; Mx = np.zeros((nc, 5)); m = (-1e18, 0, 0, 0, 0); t = np.zeros(5)
    for sg in sgs:
        for p in range(PI.shape[0]):
            for k in range(nc):
                for d in range(5):
                    z = -1e18
                    for v in range(5):
                        w = (d + v) % 5
                        if sg < 0: w = (5 - w) % 5
                        t[v] = a[k, v] + b[PI[p, k], w]; z = max(z, t[v])
                    r = 0.
                    for v in range(5): r += np.exp(t[v] - z)
                    Mx[k, d] = z + np.log(r / 5)
            for f in range(F.shape[0]):
                for q in range(5):
                    x = pr[f]
                    for k in range(nc): x += Mx[k, (F[f, k] + q) % 5]
                    if x > m[0]: m = (x, sg, p, f, q)
    return m
@njit(cache=True)
def _dec(S, lh):
    "dos leyes y una tabla que decide casilla a casilla: S[ley, casilla]. Devuelve matriz (ley, ley)"
    n, nc = S.shape; R = np.full((n, n), -1e18)
    for i in range(n):
        for j in range(i):
            r = 0.
            for k in range(nc):
                x, y = S[i, k], S[j, k]; m = max(x, y); d = m - min(x, y); r += m + (np.log1p(np.exp(-d)) if d < 30 else 0.) - 0.6931471805599453
            R[i, j] = r
    return R
class Pieza:
    __slots__ = ('n', 'L', 'usos', 'tab', 'P', 'nom', 'base', 'alt', 'ult')
    def __init__(s, L, usos=1., nom=''): s.L = L; s.n = L.ndim - 1; s.usos = usos; s.nom = nom; s.base = 1; s.alt = {}; s.ult = 0; s.fija()
    def fija(s): z = s.L - s.L.max(-1, keepdims=True); P = np.exp(z); s.P = P / P.sum(-1, keepdims=True); s.tab = np.where(s.P.max(-1) > .75, s.P.argmax(-1), 5).astype(np.int8)
    def sabe(s): return float((s.tab < 5).mean())
class Maquina:
    def __init__(s, modo='nueva', semilla=0, cuenta=True, tope=40, **o):
        s.modo, s.sem, s.cuenta, s.tope = modo, semilla, cuenta, tope; s.r = np.random.default_rng([11, semilla]); s.lib = []; s.cand = []; s.rec = {f: 0. for f in FAM}; s.rcon = {}; s.rbas = {}; s.reps = np.zeros(len(EPS)); s.op = o; s.nmun = 0
    def toma(s, L):
        "solo la Referencia: la biblioteca verdadera"
        s.lib = [Pieza(np.where(np.arange(K) == T[..., None], 0., -30.), 10., 'verdad') for T in L]
    # ---------- mundo
    def nuevo_mundo(s):
        s.X = np.zeros((0, 13), np.int64); s.Y = np.zeros((0, 5), np.int64); s.f = []; s.e = .07; s.H = {}; s.cur = None; s.n = 0; s.prox = 24
        n = s.modo in ('inventora', 'compresor', 'referencia'); s.dentro = n                          # puede usar piezas dentro de otras leyes
        o = sorted(range(len(s.lib)), key=lambda k: -s.lib[k].usos); q = s.tope * 7 // 10; s.act = sorted(o[:q] + sorted(o[q:], key=lambda k: -s.lib[k].ult)[:s.tope - q])      # no se borra nada: cada mundo prueba las mas usadas y las mas recientes
        s.defs = []; s.up = []; s.tu = sum(s.lib[k].usos for k in s.act)
        for k in s.act:
            p = s.lib[k]
            for v in PERM[p.n]: s.defs.append((k, tuple(v)))
        if s.defs: u = np.array([s.lib[k].usos for k, _ in s.defs]); m = np.array([len(PERM[s.lib[k].n]) for k, _ in s.defs]); s.up = np.log(u / s.tu / m)
        s.lcon = previo(TCON, s.rcon); s.lbas = previo(TBAS, s.rbas); s.leps = np.log((3 + s.reps) / (12 + s.reps.sum()))
        tot = sum(s.rec.values()); w = {f: (W0[f] * 12 + s.rec.get(f, 0.)) / (12 + tot) for f in FAM}
        if not s.lib: w['pieza'] = 0
        if not (s.lib and n): w.update(gp=0, pg=0, ip=0, ci=0, app=0, gg=0, pt=0)
        z = sum(w.values()); s.w = {f: math.log(x / z) if x > 0 else -np.inf for f, x in w.items()}
    def vals(s, X):
        B = base_vals(X)
        if not s.defs: return B
        o = [B]; q = np.concatenate([X[:, :5]], 1)
        for k in s.act: p = s.lib[k]; v = PERM[p.n]; o.append(p.tab[tuple(q[:, v[:, j]].T for j in range(p.n))])
        return np.concatenate(o)
    # ---------- explorar
    def explora(s, env):
        while env.quedan() > 0:
            if s.cur is None or s.cur[3] >= 14: x = env.reset(); s.cur = (x, None, 6, 0); continue
            x, p, pa, t = s.cur; a = s._elige(); y = env.step(a); s.f.append(([*x, *(p or (5,) * 5), pa, t, a], y)); s.cur = (y, x, a, t + 1); s.n += 1
            if s.n >= s.prox and env.quedan() > 0: s.cierra(); s.prox = int(s.prox * 1.6) + 6
    def _elige(s):
        c = np.bincount([f[0][12] for f in s.f], minlength=A) if s.f else np.zeros(A, int)
        if not s.H or c.min() < 4 or s.r.random() < .15: return int(s.r.choice(np.flatnonzero(c == c.min())))
        x, p, pa, t = s.cur; X = np.array([[*x, *(p or (5,) * 5), pa, t]]); g = np.zeros(A); V = s.vals(X)
        for (a, i), h in s.H.items(): P = s.dist(h, X, V)[0]; g[a] += -(P * np.log(P + 1e-9)).sum()
        return int(((g + .1) / np.sqrt(6 + c)).argmax())
    # ---------- creer
    def cierra(s):
        if len(s.f) > len(s.X): s.X = np.array([f[0] for f in s.f], np.int64); s.Y = np.array([f[1] for f in s.f], np.int64)
        s.H = {}; T = []
        for a in range(A):
            q = s.X[:, 12] == a; X, Y = s.X[q], s.Y[q]
            for i in range(M):
                if len(X) and (Y[:, i] != X[:, i]).any(): T.append((a, i, X, Y[:, i]))
        s.U = {a: s.vals(s.X[s.X[:, 12] == a]) for a in {t[0] for t in T}}
        for v in range(2):                                                                            # ruido: primero con lo barato, luego con todo
            ev = s.leps.copy()
            for a, i, X, y in T:
                m = (((s.U[a][:, None] + np.arange(K)[None, :, None]) % K == y) & (s.U[a][:, None] < 5)).sum(-1) if v == 0 else None
                if v == 0: k = m[:NB].max(); b = max(k, len(y) * .35); ev += [k * llr(e)[0] + (len(y) - k) * llr(e)[1] if k > .7 * len(y) else 0. for e in EPS]
                else: hs = s.H[a, i]; ev += [lse(np.array([h[0] + h[3] * (llr(e)[0] - llr(s.e)[0]) + h[4] * (llr(e)[1] - llr(s.e)[1]) for h in hs])) for e in EPS]
            z = np.exp(ev - ev.max()); e = float((z / z.sum()) @ EPS); 
            if v == 1 and abs(e - s.e) < .025: s.e = max(e, .004); break
            s.e = max(e, .004)
            for a, i, X, y in T: s.H[a, i] = s.ajusta(X, y, s.U[a])
        s.fza = {t: s.H[t][0][0] - len(s.Y[s.X[:, 12] == t[0]]) * L5 for t in s.H}                    # cuanto gana la mejor explicacion a no saber nada
        for t in s.H: s.H[t] = s._pesa(s.H[t])
    def _pesa(s, h): x = np.array([q[0] for q in h]); w = np.exp(x - x.max()); w /= w.sum(); k = np.argsort(-w)[:16]; k = k[w[k] > .003]; return [(float(w[j] / w[k].sum()), *h[j][1:]) for j in k]
    def ajusta(s, X, y, U):
        "lista de (log posterior, tipo, datos, aciertos, fallos)"
        n = len(y); lh, lm = llr(s.e); H = []; w = s.w; nU = len(U); up = np.concatenate([np.full(NB, -math.log(NB)), s.up]) if len(s.up) else np.full(NB, -math.log(NB)); ub = up[:NB]; l5 = math.log(K)
        def mejores(S, fam, hace, k=8):
            f = S.ravel(); q = altos(f, k, 9); m = f[q].max()
            for j in q:
                if f[j] > m - 9 and np.isfinite(f[j]): d = hace(np.unravel_index(j, S.shape)); H.append((float(f[j] + w[fam]), fam, d, 0, 0))
        E = np.zeros((nU, n, K + 1), np.float32); np.put_along_axis(E, U[:, :, None].astype(np.int64), 1, 2)     # E[u,t,v]
        yc = (y[None, :, None] - np.arange(K + 1)[None, None]) % K                                    # c que explica cada valor
        LB = np.where(yc == np.arange(K)[:, None, None], lh, lm); LB[:, :, K] = L5                       # LB[c,t,v]
        S1 = (E.reshape(nU, -1) @ LB.reshape(K, -1).T.astype(np.float32)).astype(float)                  # u + c
        mejores(S1[:NB] + ub[:, None] - l5, 'cat', lambda j: (int(j[0]), int(j[1])))
        if nU > NB: mejores(S1[NB:] + up[NB:, None] - l5, 'pieza', lambda j: (NB + int(j[0]), int(j[1])))
        mal = n - (((U[:NB, None] + np.arange(K)[None, :, None]) % K == y) & (U[:NB, None] < 5)).sum(-1).max(); esp = .8 * s.e * n; facil = n >= 8 and mal <= esp + .8 * math.sqrt(esp) + .3
        if n < 5: return s._cuenta(H, X, y, U)
        b = U[:NB]; Eb = E[:NB]; U0 = U
        if not s.dentro and nU > NB: U, up, E, nU = U[:NB], up[:NB], E[:NB], NB                       # quien no usa piezas dentro de otras leyes no paga esas cuentas
        # G(u, b)
        sub = np.arange(n) if n <= 150 else np.linspace(0, n - 1, 96).astype(int); ns = len(sub); q_ = len(GG); bs = b[:, sub]     # con muchos datos: se criba con 96 y se decide con todos
        Gb = np.concatenate([GG, np.zeros((q_, 1, K), int)], 1)[:, :, np.minimum(bs, 4)]; Z = np.where(Gb == y[sub], lh, lm); Z[:, K] = L5; Z = np.where(bs == 5, L5, Z).transpose(0, 2, 3, 1).reshape(q_ * NB, -1).astype(np.float32); ul = s.lbas; pg_ = (LG[:, None] + ul).ravel()
        def exacto(R, o, fam, k):
            if ns == n: return mejores(R, fam, lambda j: (int(j[1]) // NB, o + int(j[0]), int(j[1]) % NB), k)
            f = R.ravel(); j = altos(f, 400, 70); u, z = np.unravel_index(j, R.shape); q, w = z // NB, z % NB; u = u + o; vu, vb = U[u], b[w]
            x = np.where((vu == 5) | (vb == 5), L5, np.where(GG[q[:, None], np.minimum(vu, 4), np.minimum(vb, 4)] == y, lh, lm)).sum(1) + up[u] + pg_[z]; mejores(x[None], fam, lambda j: (int(q[j[1]]), int(u[j[1]]), int(w[j[1]])), k)
        R = E[:, sub].reshape(nU, -1) @ Z.T; R += up[:, None].astype(np.float32); R += pg_.astype(np.float32)
        exacto(R[:NB], 0, 'gb', 6)
        if nU > NB and s.dentro: exacto(R[NB:], NB, 'gp', 6)
        def limpio():
            "la mejor explicacion ya falla solo lo que falla el ruido: no hace falta buscar mas"
            if n < 20 or not H: return False
            h = max(H, key=lambda h: h[0]); return (s.dist([(1., *h[1:])], X, U0).argmax(1) != y).sum() <= esp + .8 * math.sqrt(esp) + .3
        facil = facil or limpio()
        # el resultado dice que variable mirar
        x = np.stack([X[np.arange(n), (np.minimum(U, 4) + q) % K] for q in range(K)], 1); x = np.where(U[:, None] == 5, L5, np.where(x == y, lh, lm)).sum(-1) + up[:, None] - l5
        mejores(x[:NB], 'ap', lambda j: (int(j[0]), int(j[1])), 3)
        if nU > NB and s.dentro: mejores(x[NB:], 'app', lambda j: (NB + int(j[0]), int(j[1])), 3)
        def huecos(iu, eu, piezas, fam, pu_):
            "T(.., u + c1, ..) + c para cada pieza T y cada u de iu (indices de U)"
            tu = math.log(s.tu)
            for k, p in piezas:                                                              # un hueco de la pieza lleva otra ley o el pasado: T(.., b + c1, ..) + c
                Lp = np.log(p.P * (1 - s.e) + s.e / K); ot = PERM[p.n - 1]; Zs = []; ys = y[sub]
                for h in range(p.n):
                    Q = np.moveaxis(Lp, h, 0)[(slice(None),) + tuple(X[sub][:, ot[:, j]].T for j in range(p.n - 1))]      # (v, otros, t, valor)
                    Q = np.stack([Q[:, :, np.arange(ns), (ys - q) % K] for q in range(K)]); Zs.append(np.stack([Q[:, (np.arange(K) + q) % K] for q in range(K)]))      # (c1, c, v, otros, t)
                Z = np.stack(Zs); sh = (p.n, K, K, len(ot)); Z = np.concatenate([Z, np.full((*sh[:3], 1, *Z.shape[4:]), L5)], 3).transpose(0, 1, 2, 4, 5, 3).reshape(-1, ns * (K + 1)).astype(np.float32)
                pr = pu_[:, None] - math.log(len(Z)) + math.log(p.usos) - tu; R = eu.reshape(len(iu), -1) @ Z.T; R += pr.astype(np.float32); pon = lambda w, r: (k, int(iu[w]), tuple(int(q) for q in np.unravel_index(int(r), sh)))
                if ns == n: mejores(R, fam, lambda j: pon(j[0], j[1]), 3); continue
                f = R.ravel(); j = altos(f, 40, 70); iw, ir = np.unravel_index(j, R.shape); x = []
                for w_, r_ in zip(iw, ir): g, c0, m_ = s._hueco(pon(w_, r_), X, U0); x.append(np.where(m_, Lp[g + ((y - c0) % K,)], L5).sum() + pr[w_, 0])
                mejores(np.array(x)[None], fam, lambda j: pon(iw[j[1]], ir[j[1]]), 3)
        if s.dentro and s.lib and not facil:
            huecos(np.arange(NB), Eb[:, sub], [(k, s.lib[k]) for k in s.act], 'pg', ul)
            if n >= 20 and not limpio():                                                               # dos piezas a la vez: solo las ocho mas usadas
                top = sorted(s.act, key=lambda k: -s.lib[k].usos)[:8]; iu = NB + np.array([j for j, (k, _) in enumerate(s.defs) if k in top]); huecos(iu, E[iu][:, sub], [(k, s.lib[k]) for k in top], 'pt', up[iu])
                ut = U[iu][:, sub]; Gb = np.concatenate([GG, np.zeros((q_, 1, K), int)], 1)[GP][:, :, np.minimum(ut, 4)]; Z = np.where(Gb == y[sub], lh, lm); Z[:, K] = L5; Z = np.where(ut == 5, L5, Z).transpose(0, 2, 3, 1).reshape(len(GP) * len(iu), -1).astype(np.float32)
                R = E[iu][:, sub].reshape(len(iu), -1) @ Z.T; pr = (up[iu][:, None] + up[iu][None] - math.log(len(GP))); R += np.tile(pr, (1, len(GP))).astype(np.float32); f = R.ravel(); j = altos(f, 200, 70); u, z = np.unravel_index(j, R.shape); q, k2 = GP[z // len(iu)], z % len(iu)
                vu, vw = U[iu[u]], U[iu[k2]]; x = np.where((vu == 5) | (vw == 5), L5, np.where(GG[q[:, None], np.minimum(vu, 4), np.minimum(vw, 4)] == y, lh, lm)).sum(1) + pr[u, k2]; mejores(x[None], 'gg', lambda j: (int(q[j[1]]), int(iu[u[j[1]]]), int(iu[k2[j[1]]])), 3)
                facil = limpio()
        # condiciones
        C = cond_vals(X); lc = s.lcon; mt = (np.where((U[:, None] + np.arange(K)[None, :, None]) % K == y, lh, lm)); mt[np.broadcast_to(U[:, None] == 5, mt.shape)] = L5; mt = mt.reshape(-1, n).astype(np.float32); pu = np.repeat(up, K) - l5; nb5 = NB * K
        if n >= 8 and not facil:
            S = mt @ C.T; tot = mt.sum(1)[:, None]; D = tot - S; a1, a0 = S + pu[:, None], D + pu[:, None]
            def ramas(a1, a0, fam, des):
                i1, i0 = a1.argmax(0), a0.argmax(0); v = a1.max(0) + a0.max(0) + lc
                mejores(v[None], fam, lambda j: (int(j[1]), divmod(int(i1[j[1]]) + des[0], K), divmod(int(i0[j[1]]) + des[1], K)), 6)
            ramas(a1[:nb5], a0[:nb5], 'ib', (0, 0))
            if nU > NB and s.dentro:
                ramas(a1[nb5:], a0[:nb5], 'ip', (nb5, 0)); ramas(a1[:nb5], a0[nb5:], 'ip', (0, nb5))
                Up = U[NB:]; Cp = np.stack([((Up + d) % K >= t) & (Up < 5) for d in range(K) for t in (1, 2)]).astype(np.float32).reshape(-1, n)                    # la pieza decide
                S = mt[:nb5] @ Cp.T; D = tot[:nb5] - S; a1, a0 = S + pu[:nb5, None], D + pu[:nb5, None]; i1, i0 = a1.argmax(0), a0.argmax(0); v = a1.max(0) + a0.max(0) + np.tile(up[NB:], 10) - math.log(10)
                nP = len(Up); mejores(v[None], 'ci', lambda j: ((int(j[1]) % nP + NB, int(j[1]) // nP // 2, 1 + int(j[1]) // nP % 2), divmod(int(i1[j[1]]), K), divmod(int(i0[j[1]]), K)), 5)
        if not facil and n >= 8 and not limpio(): s._nuevas(X, y, U, b, C, mt[:nb5], ub, mejores, lh, lm, lc, l5)
        return s._cuenta(H, X, y, U0)
    def _nuevas(s, X, y, U, b, C, mtb, ub, mejores, lh, lm, lc, l5):
        "tablas que no conoce nadie: evidencia integrada casilla a casilla"
        n = len(y); I = np.where(np.arange(K)[:, None] == y, lh, lm)                                  # (v, t): y = tabla
        lq = (LG[GN] + math.log(K))[:, None] + s.lbas; b8 = b.astype(np.int64); cero = np.zeros((1, n), np.int64)
        evid = lambda cel, nc: float(_evG(ID1, cero, y, cel, nc, lh, lm, L5)[0, 0])
        s5 = X[:, :5]; ma = (s5 == y[:, None]).astype(np.int8)
        for ar, f0, fg in ((2, 'n2', 'n2g'), (3, 'n3', 'n3g')):
            if ar == 3 and n < 14: break
            for v in COM[ar]:
                cel = (s5[:, v] * K ** np.arange(ar)).sum(1); nc = K ** ar; lv = -math.log(len(COM[ar]))
                mejores(np.array([[evid(cel, nc) + lv]]), f0, lambda j: (('s', tuple(v)), None), 1)
                mejores(_evG(GK, b8, y, cel, nc, lh, lm, L5) + lq + lv, fg, lambda j: (('s', tuple(v)), (int(GN[j[0]]), int(j[1]))), 3)
                mejores(np.array([[_evM(ma, cel, nc, lh, lm) + lv - (ar - 2)]]), 'nap', lambda j: (('s', tuple(v)), None), 1)
                if ar == 2 or n >= 40:                                                                # tabla nueva en una rama, la otra del catalogo
                    a = np.concatenate([C, 1 - C]); O = np.zeros((n, nc), np.float32); O[np.arange(n), cel] = 1
                    Z = np.einsum('ct,vt,tk->cvk', a, I.astype(np.float32), O, optimize=True); e1 = (lse(Z, 1) + math.log(1 / K)).sum(-1); r = mtb @ (1 - a).T + (np.repeat(ub, K) - l5)[:, None]; i0 = r.argmax(0)
                    mejores((e1 + r.max(0) + np.tile(lc, 2) - math.log(2) + lv)[None], 'ni', lambda j: (('s', tuple(v)), int(j[1]), divmod(int(i0[j[1]]), K)), 3)
                if n >= 14:                                                                           # tabla nueva que decide entre dos leyes: las 100 que mas aciertan
                    if ar == 2: g = np.argsort(-(mtb == mtb.max()).sum(1), kind='stable')[:100]; pg = (np.repeat(ub, K) - l5)[g]
                    _, cc = np.unique(cel, return_inverse=True); O = np.zeros((n, cc.max() + 1), np.float32); O[np.arange(n), cc] = 1; R = _dec((mtb[g] @ O).astype(float), lh); R += pg[:, None] + pg + lv + math.log(2)
                    mejores(R, 'nci', lambda j: (('s', tuple(v)), divmod(int(g[j[0]]), K), divmod(int(g[j[1]]), K)), 2)
        u = [k for k in range(NB) if not (k < len(BAS) and BAS[k][0] in ('lin', '0'))]; lu = s.lbas - lse(s.lbas[u])      # T(u, z): un hueco lleva otra ley o el pasado
        for k in u:
            si = b[k] < 5
            if not si.any(): continue
            for z in range(M + (len(COM[2]) if n >= 25 else 0)):
                if z < M: d, cel, nc = ('u', k, z), b[k] + K * s5[:, z], 25
                else: v = COM[2][z - M]; d, cel, nc = ('u', k, *map(int, v)), b[k] + K * s5[:, v[0]] + 25 * s5[:, v[1]], 125
                mejores(np.array([[float(_evG(ID1, cero[:, si], y[si], cel.astype(np.int64)[si], nc, lh, lm, L5)[0, 0]) + (n - si.sum()) * L5 + lu[k] - math.log(M if z < M else len(COM[2]))]]), 'n2u' if z < M else 'n3u', lambda j: (d, None), 1)
    def _cuenta(s, H, X, y, U):
        "aciertos y fallos de cada hipotesis: solo para estimar el ruido"
        H.sort(key=lambda h: -h[0]); H = H[:40] + [h for h in H[40:] if h[1] in CP][:12]; o = []; z = []
        for h in H:
            if h[1] in ('n2', 'n2g', 'n2u', 'n3', 'n3g', 'ni', 'nap', 'nci', 'n3u'): h = (h[0], h[1], (*h[2], s._llena(h, X, y, U)), 0, 0)
            elif h[1] in CP: h = s._rellena(h, X, y, U)
            z.append(h)
        z.sort(key=lambda h: -h[0])
        for k, h in enumerate(z):
            if k < 6: P = s.dist([(1., *h[1:])], X, U); m = P.max(1) > .7; b = int((P.argmax(1) == y)[m].sum()); h = (*h[:3], b, int(m.sum()) - b)
            o.append(h)
        return o
    def _como(s, f, d, X, U):
        "ley con una pieza dentro: (pieza, casilla de cada dato, y que sale con cada valor de la pieza, donde actua, la otra rama)"
        n = len(X); v5 = np.arange(K)[None].repeat(n, 0); si = np.ones(n, bool)
        def args(u): k, v = s.defs[u - NB]; return k, tuple(X[:, j] for j in v)
        if f == 'pieza': return *args(d[0]), (v5 + d[1]) % K, si, None
        if f == 'gp': b = U[d[2]]; return *args(d[1]), GG[d[0]][:, np.minimum(b, 4)].T, b < 5, None
        if f == 'app': return *args(d[0]), X[np.arange(n)[:, None], (v5 + d[1]) % K], si, None
        if f in ('pg', 'pt'): g, c0, m = s._hueco(d, X, U); return d[0], g, (v5 + c0) % K, m, None
        c = cond_vals(X)[d[0]] > 0; r, m, o = (d[1], c, d[2]) if d[1][0] >= NB else (d[2], ~c, d[1]); return *args(r[0]), (v5 + r[1]) % K, m, o
    def _rellena(s, h, X, y, U):
        "cambia 'casilla que no se sabe' por lo que dicen los datos de este mundo, integrando con lo que ya sabia la pieza"
        f, d = h[1], h[2]; lh, lm = llr(s.e); k, g, I, m, _ = s._como(f, d, X, U); p = s.lib[k]; lp = np.log(p.P + 1e-6); g = tuple(q[m] for q in g); I, z = I[m], y[m]; J = np.arange(len(z))
        if f in ('pg', 'pt'): viejo = np.log(p.P * (1 - s.e) + s.e / K)[g + ((z - d[2][2]) % K,)].sum()
        else: v = p.tab[g]; viejo = np.where(v == 5, L5, np.where(I[J, np.minimum(v, 4)] == z, lh, lm)).sum()
        L = lp.copy(); np.add.at(L, g, np.where(I == z[:, None], lh, lm)); return (float(h[0] - viejo + (lse(L, -1) - lse(lp, -1)).sum()), f, (*d, L), 0, 0)
    def _args(s, d, X, U): return tuple(X[:, j] for j in d[1]) if d[0] == 's' else (np.minimum(U[d[1]], 4).astype(int), *(X[:, j] for j in d[2:]))
    def _hueco(s, d, X, U):
        "argumentos de una pieza con un hueco ocupado por otra ley: T(.., b + c1, ..) + c"
        p = s.lib[d[0]]; h, c1, c, q = d[2]; b = U[d[1]]; g = [X[:, j] for j in PERM[p.n - 1][q]]; g.insert(h, (np.minimum(b, 4).astype(int) + c1) % K); return tuple(g), c, b < 5
    def _llena(s, h, X, y, U):
        "verosimilitud por casilla de una tabla nueva"
        d = h[2]; lh, lm = llr(s.e); ar = len(d[0][1]) if d[0][0] == 's' else len(d[0]) - 1; L = np.zeros((K,) * ar + (K,)); g = s._args(d[0], X, U); m = np.ones(len(y), bool)
        if h[1] == 'nci':                                                                             # la tabla vale 1 donde actua la primera ley y 0 donde la segunda
            r = [np.where((U[q[0]] < 5) & ((U[q[0]] + q[1]) % K == y), lh, lm) for q in (d[2], d[1])]; np.add.at(L, g, np.stack(r + [np.full(len(y), -20.)] * 3, 1)); return L
        if h[1] == 'ni': c = np.concatenate([(z := cond_vals(X)), 1 - z])[d[1]] > 0; m = c; I = np.arange(K)[None].repeat(len(y), 0)
        elif h[1] == 'nap': I = X[:, :5]
        elif d[1] is None: I = np.arange(K)[None].repeat(len(y), 0)
        else: w = U[d[1][1]]; I = GG[d[1][0]][:, np.minimum(w, 4)].T; m = w < 5
        if d[0][0] == 'u': m = m & (U[d[0][1]] < 5)
        np.add.at(L, tuple(q[m] for q in g), np.where(I == y[:, None], lh, lm)[m]); return L
    # ---------- predecir
    def dist(s, H, X, U):
        n = len(X); R = np.zeros((n, K)); J = np.arange(n)
        def uno(v, c=0): P = np.full((n, K), .2); m = v < 5; P[m] = 0; P[J[m], (v[m].astype(int) + c) % K] = 1; return P
        def empuja(P, G):                                                                             # P sobre v; G[t] = valor que sale con cada v
            o = np.zeros((n, K)); 
            for v in range(K): o[J, G[:, v]] += P[:, v]
            return o
        for h in H:
            w, f, d = h[:3]
            if f in CP and len(d) > CP[f]:
                _, g, I, m, o = s._como(f, d, X, U); L = d[-1]; z = np.exp(L - L.max(-1, keepdims=True)); P = empuja((z / z.sum(-1, keepdims=True))[g], I); P = np.where(m[:, None], P, .2 if o is None else uno(U[o[0]], o[1]))
            elif f in ('cat', 'pieza'): P = uno(U[d[0]], d[1])
            elif f in ('ap', 'app'): v = U[d[0]]; P = uno(np.where(v == 5, 5, X[J, (np.minimum(v, 4) + d[1]) % K]))
            elif f in ('gb', 'gp', 'gg'): b = U[d[2]]; P = empuja(uno(U[d[1]]), GG[d[0]][:, np.minimum(b, 4)].T); P[b == 5] = .2
            elif f in ('pg', 'pt'): p = s.lib[d[0]]; g, c0, v = s._hueco(d, X, U); P = np.where(v[:, None], p.P[g][:, (np.arange(K) - c0) % K], .2)
            elif f in ('ib', 'ip', 'ci'):
                if f == 'ci': u, k, t = d[0]; c = ((U[u] + k) % K >= t) & (U[u] < 5)
                else: c = cond_vals(X)[d[0]] > 0
                P = np.where(c[:, None], uno(U[d[1][0]], d[1][1]), uno(U[d[2][0]], d[2][1]))
            else:
                L = d[-1]; z = np.exp(L - L.max(-1, keepdims=True)); T = z / z.sum(-1, keepdims=True); P = T[s._args(d[0], X, U)]
                if f == 'nci': P = P[:, 1:2] * uno(U[d[1][0]], d[1][1]) + P[:, :1] * uno(U[d[2][0]], d[2][1])
                if d[0][0] == 'u': P = np.where((U[d[0][1]] == 5)[:, None], .2, P)
                if f == 'ni': c = np.concatenate([(q := cond_vals(X)), 1 - q])[d[1]] > 0; P = np.where(c[:, None], P, uno(U[d[2][0]], d[2][1]))
                elif f == 'nap': P = empuja(P, X[:, :5])
                elif f != 'nci' and d[1] is not None: b = U[d[1][1]]; P = empuja(P, GG[d[1][0]][:, np.minimum(b, 4)].T); P[b == 5] = .2
            R += w * P
        return R / R.sum(1, keepdims=True)
    def predice(s, X, a):
        Y = X[:, :5].copy(); U = s.vals(X)
        for (b, i), h in s.H.items():
            if b == a: Y[:, i] = s.dist(h, X, U).argmax(1)
        return Y
    # ---------- conservar
    def fin_mundo(s):
        s.nmun += 1
        if s.modo in ('nueva', 'referencia'):
            if s.modo == 'referencia': s._recuenta()
            return
        s._recuenta(); nuevas = []
        for (a, i), h in s.H.items():
            w, f, d = h[0][:3]; q = s.X[:, 12] == a; X, y = s.X[q], s.Y[q, i]; U = s.U.get(a)
            if f != 'cat' and w < .95: z = s.dist([(1., *h[0][1:])], X, U).argmax(1); w = sum(g[0] for g in h if (s.dist([(1., *g[1:])], X, U).argmax(1) == z).mean() > .97)
            if f == 'cat' or w < .5 or len(y) < 10: continue
            mal = int((s.dist([(1., *h[0][1:])], X, U).argmax(1) != y).sum()); esp = .8 * s.e * len(y)
            if mal > esp + 2 * math.sqrt(esp) + .5 or s.fza.get((a, i), 9) < s.op.get('fuerza', 8): continue   # no se guarda lo que no explica los datos o apenas gana a no saber nada
            z = s._aprende(w, f, d, X, y, U, h)
            if z is not None: nuevas.append(z)
        for L in nuevas: s._guarda(L)
        s._ordena()
    def _recuenta(s):
        if not s.cuenta: return
        for h in s.H.values():
            for q in h:
                s.rec[q[1]] = s.rec.get(q[1], 0.) + q[0]; d = q[2]
                if q[1] in ('ib', 'ip', 'ni'): t = int(TCON[(d[0] if q[1] != 'ni' else d[1]) % len(CON)]); s.rcon[t] = s.rcon.get(t, 0.) + q[0]
                j = d[2] if q[1] in ('gb', 'gp') else d[1] if q[1] == 'pg' else d[1][1] if q[1] in ('n2g', 'n3g') else d[0][1] if q[1] in ('n2u', 'n3u') else None
                if j is not None: t = int(TBAS[j]); s.rbas[t] = s.rbas.get(t, 0.) + q[0]
        if s.H: s.reps[int(np.abs(EPS - s.e).argmin())] += 1
        for r in ('rec', 'rcon', 'rbas'):
            t = sum(getattr(s, r).values())
            if t > 150: setattr(s, r, {f: x * 150 / t for f, x in getattr(s, r).items()})
    def _aprende(s, w, f, d, X, y, U, h):
        "devuelve la tabla nueva por casillas, o completa una pieza que ya existe"
        lh, lm = llr(s.e); v5 = np.arange(K)[None].repeat(len(y), 0)
        def suma(k, arg, val, m): 
            np.add.at(s.lib[k].L, tuple(x[m] for x in arg), w * np.where(val == y[:, None], lh, lm)[m])
            s.lib[k].usos += w; s.lib[k].ult = s.nmun; s.lib[k].fija()
        def args(u): k, v = s.defs[u - NB]; return k, [X[:, j] for j in v]
        if f in CP:
            if f == 'pt': s.lib[s.defs[d[1] - NB][0]].usos += w
            k, g, I, m, _ = s._como(f, d, X, U); return suma(k, g, I, m)
        if s.modo == 'memoria': return s._entera(h, X, y, U)
        if f == 'gg':
            u, z = U[d[1]], U[d[2]]; k, g = args(d[1]); suma(k, g, GG[d[0]][:, np.minimum(z, 4)].T, z < 5); k, g = args(d[2]); return suma(k, g, GG[d[0]][np.minimum(u, 4)], u < 5)
        if f == 'ci': s.lib[s.defs[d[0][0] - NB][0]].usos += w; return
        if f in ('gb', 'ib', 'ap'): return s._entera(h, X, y, U) if f == 'gb' else None
        if f == 'nci': L = d[-1].copy(); L[..., 2:] = L[..., :2].min(-1, keepdims=True) - 2; return L
        return d[-1]
    def _entera(s, h, X, y, U):
        "la ley entera como tabla de las variables que usa (hasta 3; la Memoria, hasta 4), si no depende del pasado"
        R = np.array(list(it.product(range(K), repeat=M))); n = len(R); P = None; v = []
        for q in range(8):                                                                           # ocho pasados distintos: si la prediccion cambia, la ley depende del pasado y no es una tabla
            Xr = np.concatenate([R, np.full((n, 5), 5) if q == 0 else R[(np.arange(n) * 7 + 391 * q) % n], np.full((n, 1), 6 if q == 0 else q % A), np.full((n, 1), q)], 1); Pq = s.dist(h[:1], Xr, s.vals(Xr))
            if P is None: P = Pq
            elif (np.abs(P - Pq).max(1) > .3).mean() > .01: return
        P = P.reshape((K,) * M + (K,))
        for j in range(M):
            if np.abs(P - P.mean(j, keepdims=True)).max() > .3: v.append(j)
        if len(v) not in ((2, 3, 4) if s.modo == 'memoria' else (2, 3)): return
        lh, lm = llr(s.e); L = np.log(P.mean(tuple(j for j in range(M) if j not in v)) + .05)          # lo no visto queda solo como sospecha (3 nats); lo visto, con sus datos
        np.add.at(L, tuple(X[:, j] for j in v), np.where(np.arange(K) == y[:, None], lh, lm)); return L
    def _alinea(s, A_, B_):
        "mejor forma de encajar B sobre A y cuanto gana frente a tenerlas aparte. La Inventora ademas prueba disfraces"
        n = A_.ndim - 1; ev = lambda L: (lse(L, -1) + math.log(1 / K)).sum(); inv = s.modo == 'inventora'; F = ALT[n] if inv else ALT[n][:1]; pr = np.full(len(F), -math.log(2 * max(1, len(F) - 1))); pr[0] = -math.log(2) if inv else 0
        x, sg, p, f, q = _enc(A_.reshape(-1, K).copy(), B_.reshape(-1, K).copy(), PERI[n], F, pr, np.array([1, -1] if inv else [1])); return x - ev(A_) - ev(B_) - math.log(len(PERI[n]) * K * (2 if inv else 1)), (sg, list(it.permutations(range(n)))[p], f, q)
    def _viste(s, B_, z):
        "aplica a B el encaje que dio _alinea"
        n = B_.ndim - 1; sg, p, f, q = z; C = B_.transpose(*p, n).reshape(-1, K); C = C[:, (-np.arange(K)) % K] if sg < 0 else C
        return np.take_along_axis(C, (np.arange(K)[None] + ALT[n][f][:, None] + q) % K, 1).reshape(B_.shape)
    def _suma(s, p, L, z, usos):
        "mete una observacion de la misma pieza y, si casi siempre llega con el mismo disfraz, cambia la forma de referencia"
        p.L = p.L + s._viste(L, z); p.usos += usos; p.ult = s.nmun; f = z[2]
        if f == 0: p.base += 1
        else:
            p.alt[f] = p.alt.get(f, 0) + 1
            if p.alt[f] > p.base: g = ALT[p.n][f]; p.L = np.take_along_axis(p.L.reshape(-1, K), (np.arange(K)[None] - g[:, None]) % K, 1).reshape(p.L.shape); p.base, p.alt = p.alt[f], {}
        p.fija()
    def _guarda(s, L):
        "busca la pieza con la que mejor encaja; si ninguna, es nueva. El Compresor la tiene de candidata hasta que se repite (entonces guardarla acorta la descripcion)"
        def mejor(lib, suelo):
            m = (suelo, None, None)
            for k, p in enumerate(lib):
                if p.n != L.ndim - 1: continue
                g, z = s._alinea(p.L, L); g += 2 + math.log(p.usos / 3)                               # una pieza muy vista necesita menos pruebas; la primera vez, como si hubiera tres por descubrir
                if g > m[0]: m = (g, k, z)
            return m
        _, k, z = mejor(s.lib, 3.)
        if k is not None: return s._suma(s.lib[k], L, z, 1.)
        n = Pieza(L.copy()); n.ult = s.nmun
        if s.modo != 'compresor': return s.lib.append(n)
        _, k, z = mejor(s.cand, 3.)
        if k is None: s.cand.append(n); return
        s._suma(s.cand[k], L, z, 1.); s.lib.append(s.cand.pop(k))
    def _ordena(s):
        "junta piezas que resultan ser la misma y olvida las menos usadas"
        if s.nmun % 5 == 0:
            k = 0
            while k < len(s.lib):
                j = k + 1
                while j < len(s.lib):
                    a, b = s.lib[k], s.lib[j]
                    if a.n == b.n and (r := s._alinea(a.L, b.L))[0] > 4: s._suma(a, b.L, r[1], b.usos); s.lib.pop(j)
                    else: j += 1
                k += 1
