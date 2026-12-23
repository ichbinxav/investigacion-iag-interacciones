"""Explicaciones ajenas al catalogo de un objetivo (accion, variable). Todas son 'funcion fija de lo visible y del contexto + ruido comun',
asi que se comparan con la misma verosimilitud exacta para cada nivel de ruido publico. El previo de todas juntas suma como mucho 1."""
import os, sys, itertools as it
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contextos import *
D4 = LQ - LF; L5 = math.log(K)
@njit(cache=True)
def _ev_celdas(cel, res, par, D4, L5):
    "tabla con entradas desconocidas: para cada par (fila de cel, fila de res), log evidencia sin el termino n*LF. res<0: fila ignorada"
    Q, n, E = len(par), cel.shape[1], len(D4); out = np.zeros((Q, E)); mx = cel.max() + 1; cnt = np.zeros((mx, 5), np.int64); vis = np.zeros(n, np.int64); tab = np.exp(-np.outer(D4, np.arange(n + 1)))
    for q in range(Q):
        c, r = cel[par[q, 0]], res[par[q, 1]]; m = 0
        for t in range(n):
            if r[t] < 0: continue
            if cnt[c[t]].sum() == 0: vis[m] = c[t]; m += 1
            cnt[c[t], r[t]] += 1
        for j in range(m):
            k = cnt[vis[j]]; kx = k.max()
            for e in range(E):
                z = 0.
                for v in range(5): z += tab[e, kx - k[v]]
                out[q, e] += kx * D4[e] + np.log(z) - L5
            cnt[vis[j]] = 0
    return out
@njit(cache=True)
def _ev_pares(H, Z, ep, nep, lp, D4):
    "dos leyes repartidas por una variable oculta de dos valores con arranque desconocido en cada episodio"
    L, n = H.shape; C, E = Z.shape[0], len(D4); out = np.full((C, L * (L - 1) // 2, E), 0.); K0 = np.zeros((L, nep)); K1 = np.zeros((L, nep))
    for c in range(C):
        K0[:] = 0; K1[:] = 0
        for l in range(L):
            for t in range(n):
                if H[l, t]:
                    if Z[c, t]: K1[l, ep[t]] += 1
                    else: K0[l, ep[t]] += 1
        q = 0
        for i in range(L):
            for j in range(i + 1, L):
                for e in range(E):
                    z = 0.
                    for p in range(nep):
                        x = (K0[i, p] + K1[j, p]) * D4[e]; y = (K0[j, p] + K1[i, p]) * D4[e]; m = max(x, y); z += m + np.log(np.exp(x - m) + np.exp(y - m)) - .6931471805599453
                    out[c, q, e] = z + lp[i] + lp[j] + .6931471805599453
                q += 1
    return out
def _aciertos(V, W, y, op, top):
    "las 'top' composiciones op(V[i],W[j])+desplazamiento con mas aciertos: filas (aciertos, i, j, desplazamiento). Productos de matrices en vez de bucles"
    f = lambda x: x.astype(np.float32); a, n = V.shape; U = f(V[:, :, None] == np.arange(K)).reshape(a, -1); T = []
    for d in range(K):
        z = (y - d) % K
        if op == 0: B = U @ f((((z[None] - W) % K)[:, :, None] == np.arange(K))).reshape(len(W), -1).T
        elif op == 1: B = f(V <= z) @ f(W <= z).T - f(V < z) @ f(W < z).T
        elif op == 2: B = f(V >= z) @ f(W >= z).T - f(V > z) @ f(W > z).T
        else: B = U @ f((W[:, :, None] * np.arange(K)) % K == z[None, :, None]).reshape(len(W), -1).T
        m = float(B.max()); q = np.flatnonzero(B > m - .5)
        while len(q) < top and m > 0: m -= 1; q = np.flatnonzero(B > m - .5)
        q = q[np.argsort(-B.flat[q], kind='stable')[:top]]; T += [(int(round(float(B.flat[s]))), *(int(x) for x in np.unravel_index(s, B.shape)), d) for s in q]
    T.sort(key=lambda x: -x[0]); return T[:top]
@njit(cache=True)
def _lsk(Kt, lp, D4, n):
    "log-suma sobre leyes: Kt[puerta, ley] aciertos -> (puerta, ruido)"
    G, L = Kt.shape; E = len(D4); out = np.zeros((G, E)); p = np.exp(lp); tab = np.exp(-np.outer(D4, np.arange(n + 1))); c = np.zeros(n + 1)
    for g in range(G):
        kx = 0; c[:] = 0
        for l in range(L):
            k = int(Kt[g, l]); c[k] += p[l]
            if k > kx: kx = k
        for e in range(E):
            z = 0.
            for k in range(kx + 1): z += c[k] * tab[e, kx - k]
            out[g, e] = kx * D4[e] + np.log(z)
    return out
@njit(cache=True)
def _ev_trios(H, Z, ep, nep, lp, D4):
    "tres leyes en rueda con arranque desconocido"
    L, n = H.shape; C, E = Z.shape[0], len(D4); best = np.full((C, E), -1e300); arg = np.zeros((C, E, 3), np.int64); acc = np.full((C, E), -1e300); Kk = np.zeros((L, 3, nep), np.int64); N = n + 1; LT = np.zeros((E, N, N)); kk = np.zeros((nep, 3), np.int64)
    for e in range(E):
        for u in range(N):
            for v in range(N): LT[e, u, v] = np.log(1 + np.exp(-u * D4[e]) + np.exp(-v * D4[e])) - 1.0986123
    for c in range(C):
        Kk[:] = 0
        for l in range(L):
            for t in range(n):
                if H[l, t]: Kk[l, Z[c, t], ep[t]] += 1
        for i in range(L):
            for j in range(L):
                for k in range(L):
                    if not (i < j and i < k and j != k): continue
                    sm = 0
                    for p in range(nep):
                        u0 = Kk[i, 0, p] + Kk[j, 1, p] + Kk[k, 2, p]; u1 = Kk[i, 1, p] + Kk[j, 2, p] + Kk[k, 0, p]; u2 = Kk[i, 2, p] + Kk[j, 0, p] + Kk[k, 1, p]
                        if u1 > u0: u0, u1 = u1, u0
                        if u2 > u0: u0, u2 = u2, u0
                        sm += u0; kk[p, 0] = u0 - u1; kk[p, 1] = u0 - u2
                    for e in range(E):
                        z = lp[i] + lp[j] + lp[k] + 1.0986 + sm * D4[e]
                        for p in range(nep): z += LT[e, kk[p, 0], kk[p, 1]]
                        if z > best[c, e]: best[c, e] = z; arg[c, e, 0] = i; arg[c, e, 1] = j; arg[c, e, 2] = k
                        d = max(acc[c, e], z); acc[c, e] = d + np.log(np.exp(acc[c, e] - d) + np.exp(z - d))
    return acc, arg
OC3 = [('modo',), ('paso%', 3)] + [('veces%', b, 3) for b in range(A)]
TOPA, TOPC = 8, 40
BASE71 = CAT[::K]; NB = len(BASE71); COMP = [('+', NB, len(BN)), ('max', NL, NL), ('min', NL, NL), ('*', NL, NL)]
# ---------- familias fijas y su previo
g = {}
for q, n in enumerate(BN): g.setdefault((n[0], len(n[1]) if isinstance(n[1], tuple) and n[0] not in ('lineal',) and not isinstance(n[1][0], str) else sum(x > 0 for x in n[1]) if n[0] == 'lineal' else 0), []).append(q)
PA_ = np.zeros(len(BN))
for q in g.values(): PA_[q] = -math.log(len(g)) - math.log(len(q))
PA_ = np.repeat(PA_ - L5, K)                                                        # por desplazamiento
PB_ = np.array([math.log(.5 / NVIS) if k < NVIS else math.log(.5 / (len(PUERTAS) - NVIS)) for k in range(len(PUERTAS))])
# leyes con entradas del pasado: (contexto, op, entrada u, variable visible o segunda entrada)
OPS = {'+': lambda x, y: x + y, '-': lambda x, y: x - y, '-r': lambda x, y: y - x, 'max': np.maximum, 'min': np.minimum, '*': lambda x, y: x * y}
def _u(k, sub, c):
    "valor de la entrada (o -1 si aun no existe) a partir del indice de contexto"
    if k[0] in ('paso%', 'veces%', 'suma'): return c
    if k[0] in ('maxh', 'minh', 'inicial', 'registro'): return np.where(c == K, -1, c)
    if k[0] == 'antes' and len(k) == 2: return np.where(c == K, -1, c)
    if k[0] == 'antes': return np.where(c == K * K, -1, c // K if sub == 0 else c % K)
    v = c % (K + 1) if sub == 0 else c // (K + 1); return np.where(v == K, -1, v)      # antes2
def _ext():
    N = []; E = [(('antes', x), 0) for x in range(M)] + [(('antes2', x), 1) for x in range(M)] + [(('paso%', 5), 0)] + [(('veces%', b, 5), 0) for b in range(A)] + [((q, x), 0) for q in ('suma', 'maxh', 'minh', 'inicial') for x in range(M)] + [(('registro', b, x), 0) for b in range(A) for x in range(M)]
    for k, sub in E:
        for a in range(1, K): N.append((k, 'lin', sub, a))
        for y in range(M):
            for o in OPS: N.append((k, o, sub, ('s', y)))
    for x, y in it.combinations(range(M), 2):
        for o in OPS:
            if o != '-r': N.append((('antes', x, y), o, 0, ('u', 1)))
    for x in range(M):
        for o in OPS: N.append((('antes2', x), o, 0, ('u', 1)))
    return N
EXT = _ext(); PC_ = np.full(len(EXT) * K, -math.log(len(EXT) * K))
def _vext(q, c, sx):
    "valor de la ley q con contexto c y estados sx (misma forma); -1 si la entrada no existe"
    k, o, sub, w = EXT[q]; u = _u(k, sub, c)
    if o == 'lin': return np.where(u < 0, -1, w * u % K)
    z = S[sx, w[1]] if w[0] == 's' else _u(k, 1, c); return np.where((u < 0) | (z < 0), -1, OPS[o](u, z) % K)
_ku = {}; _kw = {}
for k, o, sub, w in EXT: _ku.setdefault((k, sub), len(_ku)); _kw.setdefault(w if not isinstance(w, tuple) else w if w[0] == 's' else (k, 1), len(_kw))
EU = np.array([_ku[k, sub] for k, o, sub, w in EXT]); EW = np.array([_kw[w if not isinstance(w, tuple) else w if w[0] == 's' else (k, 1)] for k, o, sub, w in EXT]); EO = [o for k, o, sub, w in EXT]
EB = [(o, np.array([q for q in range(len(EXT)) if EO[q] == o])) for o in ('lin', *OPS)]
def _vtodas(v, si):
    U = np.stack([_u(k, sub, v[k]) for k, sub in _ku]); W = np.stack([np.full(len(si), w) if not isinstance(w, tuple) else S[si, w[1]] if w[0] == 's' else _u(w[0], w[1], v[w[0]]) for w in _kw]); R = np.empty((len(EXT), len(si)), np.int64)
    for o, q in EB: a, b = U[EU[q]], W[EW[q]]; R[q] = np.where((a < 0) | (b < 0), -1, (a * b if o == 'lin' else OPS[o](a, b)) % K)
    return R
# tablas: (celdas, resto). resto = ley que se resta antes. celdas = subconjunto visible, contexto o contexto x variable
CONO = [k for k in CTX if k != ('modo',)]; KSUM = np.cumsum([0] + [CTX[k].n for k in CONO])
RES = [None] + [LEYES[q * K] for q in range(NL // K)]; VRES = np.concatenate([np.zeros((1, NS), np.int8), CAT[::K]])   # leyes base, sin desplazamiento
SUBV = [s for k in range(4) for s in it.combinations(range(M), k)]; CELV = np.stack([sum((S[:, i] * K ** p for p, i in enumerate(s)), np.zeros(NS, np.int64)) for s in SUBV])
LINQ = {(l[2], l[1]): q for q, l in enumerate(RES) if l and l[0] == 'lin'}
TV = [(q, 0) for q in range(len(SUBV))] + [(q, LINQ[z, c]) for q, s in enumerate(SUBV) if 1 <= len(s) <= 2 for z in range(M) if z not in s for c in range(1, K)]
TC = [(q, r) for q in range(len(CONO)) for r in range(len(RES))]; CX = [q for q, k in enumerate(CONO) if CTX[k].n <= 8]; TX = [(j * M + x, 0) for j in range(len(CX)) for x in range(M)]
PD_ = np.concatenate([np.full(len(SUBV), -math.log(2 * len(SUBV))), np.full(len(TV) - len(SUBV), -math.log(2 * (len(TV) - len(SUBV))))]) + math.log(.4)
PT_ = np.full(len(TC), math.log(.4 / len(TC))); PX_ = np.full(len(TX), math.log(.2 / len(TX)))
# desfase oculto: y = base(s) + m*deriva + h0, con h0 desconocido por episodio
DER = [(None, 0)] + [(k, m) for k in [('paso%', 5)] + [('veces%', b, 5) for b in range(A)] + [('suma', x) for x in range(M)] for m in range(1, K)]
TO = [(d, r) for d in range(len(DER)) for r in range(len(RES))]; PO_ = np.array([math.log((.5 if d == 0 else .5 / (len(DER) - 1)) / len(RES)) for d, r in TO]); PP_ = np.full(len(OCULTOS), -math.log(len(OCULTOS)))
PREVIO = dict(func=PA_ + math.log(.24), puerta=PB_ + math.log(.22), pasado=PC_ + math.log(.1), arbol=np.full(TOPA * 2, math.log(.03)), comp=np.full(TOPC, 0.), tabla=PD_ + math.log(.12), tctx=PT_ + math.log(.07), tcx=PX_ + math.log(.05), desfase=PO_ + math.log(.04), oculta=PP_ + math.log(.06), oculta3=np.full(len(OC3), math.log(.02 / len(OC3))))
TOP_COMP = math.log(.06)
RAMA = [(k, t) for k, _, t in PUERTAS]
def ctxval(F):
    v = {k: CTX[k].val(F).astype(np.int64) for k in CONO}; v[('modo',)] = np.zeros(len(F), np.int64); return v
class Hip:
    "una explicacion: P[contexto, estado] = distribucion del valor limpio. oculta=True: el contexto se conoce salvo una suma de arranque en Z_n"
    __slots__ = ('fam', 'item', 'ctx', 'P', 'oculta', 'w', 'nom')
    def __init__(s, fam, item, ctx, P, oculta=False, nom=''): s.fam, s.item, s.ctx, s.P, s.oculta, s.w, s.nom = fam, item, ctx, P, oculta, 0., nom
def uno(V):
    "(n,3125) enteros, -1 = no se sabe -> distribucion"
    P = np.zeros(V.shape + (K,), np.float32); m = V < 0; np.put_along_axis(P, np.maximum(V, 0)[..., None].astype(np.int64), 1., -1); P[m] = 1 / K; return P
def despl(ctx):
    "contexto de desfase: valor relativo z (con h0=0) y matriz siguiente"
    _, d = ctx; k, m = DER[d]; return k, m
class Ajenas:
    def __init__(self, F, i, lp, reserva=True, vals=None):
        self.F, self.lp, self.n = F, lp, len(F); si = F[:, 2]; y = S[F[:, 4], i]; self.si, self.y = si, y; n = self.n; v = self.v = vals or ctxval(F); b = (n * LF)[None]; self.ll = L = {}
        R = (y[None] - BV[:, si]) % K; C = np.stack([(R == c).sum(1) for c in range(K)], 1).ravel(); L['func'] = C[:, None] * D4[None] + b
        self.H = H = (CAT[:, si] == y[None]).astype(np.float32); G = np.stack([t[v[k], si] if k else t[0, si] for k, t in RAMA]).astype(np.float32); self.K1 = H @ G.T; self.K0 = H.sum(1)[:, None] - self.K1; assert np.isfinite(self.K1).all()
        lk = self.lk = lambda Q: _lsk(np.ascontiguousarray(Q.T.astype(np.float64) + .5).astype(np.int64), lp, D4, n); L['puerta'] = lk(self.K1) + lk(self.K0) + b
        U = _vtodas(v, si); m = U >= 0; nv = m.sum(1); X = (y[None] - U) % K; C = np.stack([((X == c) & m).sum(1) for c in range(K)], 1)
        L['pasado'] = (C[:, :, None] * D4 + (nv[:, None] * LF - (n - nv)[:, None] * L5)[:, None, :]).reshape(-1, len(EPS))
        self.res = res = ((y[None] - VRES[:, si]) % K).astype(np.int64)
        if reserva: L['tabla'] = _ev_celdas(CELV[:, si], res, np.array(TV), D4, L5) + b
        cc = np.stack([v[k] for k in CONO]); L['tctx'] = _ev_celdas(cc, res, np.array(TC), D4, L5) + b
        self.cx = np.stack([v[CONO[q]] * K + S[si, x] for q in CX for x in range(M)]); L['tcx'] = _ev_celdas(self.cx, res, np.array(TX), D4, L5) + b
        _, self.ep = np.unique(F[:, 0], return_inverse=True); nep = self.ep.max() + 1
        rd = np.stack([(res - (mm * v[k] if k else 0)) % K for k, mm in DER]).reshape(-1, n); L['desfase'] = _ev_celdas(self.ep[None], rd, np.stack([np.zeros(len(rd), np.int64), np.arange(len(rd))], 1), D4, L5) + b
        # dos leyes con reparto oculto: lista corta de leyes
        t = H.sum(1) + .3 * lp; c = list(np.argsort(-t)[:5])
        for l in c[:5]: c += list(np.argsort(-(H @ (1 - H[l]) + .3 * lp))[:4])
        for p in range(nep):
            q = self.ep == p
            if q.sum() >= 4: c.append(int((H[:, q].sum(1) + .3 * lp).argmax()))
        tt = H.sum(1) + .3 * lp
        self.cor = c = np.array(sorted(set(int(q) for q in c))[:45]); Z = np.stack([v[k] for k in OCULTOS]); self.Z = Z
        O = _ev_pares(H[c].astype(np.uint8), Z, self.ep, nep, lp[c], D4); self.par = O.argmax(1); L['oculta'] = lse(O, 1) + b
        self.tt, self.nep, self.G = tt, nep, G; self.fondo = False; self.hj = None
    def profundiza(self, topa=TOPA):
        "lo caro: tres valores ocultos, arbol de dos niveles y composicion de dos leyes"
        if self.fondo: return
        self.fondo = True; c, tt, v, H, lp, nep, L, n = self.cor, self.tt, self.v, self.H, self.lp, self.nep, self.ll, self.n; b = (n * LF)[None]; self.topa = topa
        if True:
            c3 = self.c3 = c[np.argsort(-tt[c])[:18]]; Z3 = np.stack([v[k] % 3 for k in OC3]); acc, self.tri = _ev_trios(H[c3].astype(np.uint8), Z3, self.ep, nep, lp[c3], D4); L['oculta3'] = acc + b
            self._arbol(self.G, b); self._comp(b)
    def _arbol(self, G, b):
        "puerta dentro de una rama de las mejores puertas"
        H = self.H; j = lse(self.ll['puerta'] + PREVIO['puerta'][:, None], 1); self.pa = P = np.argsort(-j)[:self.topa]; self.ar = []; E = []
        for q in P:
            for r in (0, 1):
                m = G[q] if r else 1 - G[q]; Hm = H * m; k1 = Hm @ G.T; k0 = Hm.sum(1)[:, None] - k1; ot = self.K0[:, q] if r else self.K1[:, q]
                e = self.lk(k1) + self.lk(k0) + self.lk(ot[:, None]) + PB_[:, None]; self.ar.append((k1, k0, ot, e)); E.append(lse(e, 0) + PB_[q])
        self.ll['arbol'] = np.array(E) + b
    def _comp(self, b):
        "op(ley, ley o funcion) + desplazamiento. Se guardan las mejores; el previo cuenta todas las posibles"
        c = []; n = self.n; m0 = self.H.sum(1).max()
        for o, (op, na, nb) in enumerate(COMP):
            V = (BASE71 if o == 0 else CAT)[:, self.si]; W = (BV if o == 0 else CAT)[:, self.si]; pl = -math.log(4 * na * nb * K)
            c += [(o, int(i), int(j), int(d), int(f), pl) for f, i, j, d in _aciertos(V.astype(np.int64), W.astype(np.int64), self.y, o, TOPC // 4)]
        self.co = c; self.ll['comp'] = np.array([x[5] + TOP_COMP + x[4] * D4 for x in c]) + b
    def puntua(self, we, previo, fams=None):
        "log-puntos por familia y evidencia total por nivel de ruido"
        w = np.log(np.maximum(we, 1e-9)); self.pt = {f: lse(x + previo[f][:len(x), None] + w, 1) for f, x in self.ll.items()}
        self.ev = lse(np.stack([lse(x + previo[f][:len(x), None], 0) for f, x in self.ll.items()]), 0); self.tot = lse(np.array([lse(x) for x in self.pt.values()])); return self.ev
    def bien(self, we):
        "hay ya una explicacion concreta (no una tabla) cuyos fallos cuadran con el ruido"
        e = int(np.argmax(we)); n = self.n; esp = n * (QE[e] * LQ[e] + (1 - QE[e]) * LF[e]); de = math.sqrt(n * QE[e] * (1 - QE[e])) * D4[e]
        return any(self.ll[f][int(p.argmax()), e] - (0 if f not in ('puerta', 'oculta') else -8) > esp - 1.5 * de - 1 and p.max() > self.tot - 2 for f, p in self.pt.items() if f in ('func', 'pasado', 'puerta', 'oculta', 'desfase', 'tctx'))
    def mejores(self, we, k=6, piso=.01):
        T = [(float(x), f, int(q)) for f, p in self.pt.items() for q in np.argsort(-p)[:k] for x in [p[q]]]; T.sort(reverse=True); T = [t for t in T[:k] if t[0] > T[0][0] + math.log(piso)]; e = int(np.argmax(we)); h = []
        for x, f, q in T: z = self.hace(f, q, e); z.w = x; h.append(z)
        w = np.array([z.w for z in h]); w = np.exp(w - lse(w))
        for z, q in zip(h, w): z.w = float(q)
        return h
    def _mez(self, k, e):
        w = self.lp + k * D4[e]; w = np.exp(w - lse(w)); P = np.zeros((NS, K), np.float32)
        for l in np.flatnonzero(w > min(.01, w.max() * .5)): P[np.arange(NS), CAT[l]] += w[l]
        return P / P.sum(1, keepdims=True), int(w.argmax())
    def _cel(self, cel, r, nc, e):
        C = np.zeros((nc, K)); np.add.at(C, (cel, r), 1); C = C * D4[e]; C = np.exp(C - C.max(1, keepdims=True)); return (C / C.sum(1, keepdims=True)).astype(np.float32)
    def _gira(self, T, r):
        "T[...,3125 o 1,5] distribucion del resto -> distribucion de y sumando la ley base r"
        I = (np.arange(K)[None] - VRES[r][:, None]) % K; return np.take_along_axis(np.broadcast_to(T, T.shape[:-2] + (NS, K)), np.broadcast_to(I, T.shape[:-2] + (NS, K)), -1)
    def hace(self, f, q, e):
        if f == 'func': return Hip(f, q, None, uno((BV[q // K] + q % K)[None] % K), nom=f'{BN[q // K]}+{q % K}')
        if f == 'puerta':
            k, t = RAMA[q]; a, la = self._mez(self.K1[:, q], e); b, lb = self._mez(self.K0[:, q], e); P = np.where(t[..., None] > 0, a[None], b[None]).astype(np.float32); return Hip(f, q, k, P, nom=f'si {PUERTAS[q][1]}: {LEYES[la]} si no {LEYES[lb]}')
        if f == 'pasado':
            j, c = divmod(q, K); k = EXT[j][0]; n = CTX[k].n; V = _vext(j, np.repeat(np.arange(n)[:, None], NS, 1), np.repeat(np.arange(NS)[None], n, 0)); return Hip(f, q, k, uno(np.where(V < 0, -1, (V + c) % K)), nom=f'{EXT[j]}+{c}')
        if f == 'tabla':
            c, r = TV[q]; T = self._cel(CELV[c][self.si], self.res[r], K ** len(SUBV[c]), e); return Hip(f, q, None, self._gira(T[CELV[c]], r)[None], nom=f'tabla {SUBV[c]} resto {RES[r]}')
        if f == 'tctx':
            c, r = TC[q]; k = CONO[c]; T = self._cel(self.v[k], self.res[r], CTX[k].n, e); return Hip(f, q, k, self._gira(T[:, None, :], r), nom=f'tabla de {k} + {RES[r]}')
        if f == 'tcx':
            j, x = divmod(q, M); k = CONO[CX[j]]; n = CTX[k].n; T = self._cel(self.cx[q], self.res[0], n * K, e).reshape(n, K, K); return Hip(f, q, k, T[:, S[:, x]], nom=f'tabla de {k} y var {x}')
        if f == 'desfase':
            d, r = TO[q]; V = (np.arange(K)[:, None] + VRES[r][None]) % K; return Hip(f, q, ('desfase', d), uno(V), True, nom=f'desfase oculto {DER[d]} + {RES[r]}')
        if f == 'arbol':
            g, r = divmod(q, 2); g = int(self.pa[g]); k1, k0, ot, ev = self.ar[q]; s = int(ev[:, e].argmax()); A1, l1 = self._mez(k1[:, s], e); A0, l0 = self._mez(k0[:, s], e); Ot, lo = self._mez(ot, e)
            (kg, tg), (ks, ts) = RAMA[g], RAMA[s]; ctx = kg if ks is None or ks == kg else ks if kg is None else ('par', kg, ks); n = nctx(ctx)
            ig = np.arange(n) % nctx(kg) if ctx is not None and ctx[0] == 'par' else np.arange(n) if kg is not None else np.zeros(n, int); is_ = np.arange(n) // nctx(kg) if ctx is not None and ctx[0] == 'par' else np.arange(n) if ks is not None else np.zeros(n, int)
            Tg = (tg[ig] > 0) == bool(r); Ts = ts[is_] > 0; P = np.where(Tg[..., None], np.where(Ts[..., None], A1[None], A0[None]), Ot[None]).astype(np.float32)
            return Hip(f, q, ctx, P, nom=f'si {PUERTAS[g][1]}=={r}: (si {PUERTAS[s][1]}: {LEYES[l1]} si no {LEYES[l0]}) si no {LEYES[lo]}')
        if f == 'comp':
            o, i, j, d = self.co[q][:4]; X = (BASE71 if o == 0 else CAT)[i].astype(int); Y = (BV if o == 0 else CAT)[j].astype(int); V = X + Y if o == 0 else np.maximum(X, Y) if o == 1 else np.minimum(X, Y) if o == 2 else X * Y
            return Hip(f, q, None, uno((V + d)[None] % K), nom=f'{COMP[o][0]}({LEYES[i * K] if o == 0 else LEYES[i]}, {BN[j] if o == 0 else LEYES[j]})+{d}')
        if f == 'oculta3':
            t = self.c3[self.tri[q, e]]; return Hip(f, q, ('oculta3',) + OC3[q], uno(CAT[t].astype(np.int64)), True, nom=f'oculta de 3 {OC3[q]}: {[LEYES[l] for l in t]}')
        i, j = self._par(self.par[q, e]); a, b = self.cor[i], self.cor[j]; return Hip(f, q, ('oculta',) + OCULTOS[q], uno(np.stack([CAT[a], CAT[b]]).astype(np.int64)), True, nom=f'oculta {OCULTOS[q]}: {LEYES[a]} / {LEYES[b]}')
    def _par(self, q):
        L = len(self.cor)
        for i in range(L):
            if q < L - 1 - i: return i, i + 1 + q
            q -= L - 1 - i
# ---------- contexto de una explicacion: valor (relativo si es oculta) y siguiente
def nctx(k): return 1 if k is None else K if k[0] == 'desfase' else 2 if k[0] == 'oculta' else 3 if k[0] == 'oculta3' else nctx(k[1]) * nctx(k[2]) if k[0] == 'par' else CTX[k].n
def vctx(k, F, v=None):
    if k is None: return np.zeros(len(F), np.int64)
    if k[0] == 'desfase': d, m = DER[k[1]]; return np.zeros(len(F), np.int64) if d is None else m * CTX[d].val(F) % K
    if k[0] in ('oculta', 'oculta3'): return CTX[k[1:]].val(F)
    if k[0] == 'par': return vctx(k[1], F) + nctx(k[1]) * vctx(k[2], F)
    return CTX[k].val(F)
def sctx(k, a):
    if k is None: return np.zeros((1, NS), np.int64)
    if k[0] == 'oculta': return CTX[k[1:]].sig(a)
    if k[0] == 'oculta3': return np.arange(3)[:, None] * np.ones((1, NS), int) if k[1] == 'modo' else CTX[k[1:]].sig(a)
    if k[0] == 'par': n = nctx(k[1]); q = np.arange(nctx(k)); return sctx(k[1], a)[q % n] + n * sctx(k[2], a)[q // n]
    if k[0] != 'desfase': return CTX[k].sig(a)
    d, m = DER[k[1]]; o = np.arange(K)[:, None]
    inc = np.zeros(NS, int) if d is None else np.ones(NS, int) if d[0] == 'paso%' else np.full(NS, int(d[1] == a)) if d[0] == 'veces%' else S[:, d[1]]
    return (o + m * inc[None]) % K
def predic(h, F, y, eps, corta=None):
    "distribucion de cada fila; si hay oculta, filtra el arranque con las filas anteriores del mismo episodio (columna 0)"
    z = vctx(h.ctx, F); si = F[:, 2]
    if not h.oculta: return h.P[z, si].astype(float)
    n = nctx(h.ctx); out = np.zeros((len(F), K)); b = None; ant = None
    for t in range(len(F)):
        if F[t, 0] != ant: b = np.full(n, 1 / n); ant = F[t, 0]
        Q = h.P[(z[t] + np.arange(n)) % n, si[t]]; out[t] = b @ Q
        if y[t] >= 0: b = b * ((1 - eps) * Q[:, y[t]] + eps / K + 1e-6); b /= b.sum()
    return out
if __name__ == '__main__':
    print({k: (len(v), round(float(np.exp(v).sum()), 3)) for k, v in PREVIO.items()}, 'total', round(sum(float(np.exp(v).sum()) for v in PREVIO.values()), 3))
