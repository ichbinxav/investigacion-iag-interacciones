"""Lenguaje ENTEROS: estado visible y salidas enteras pequenas, de cualquier forma. Una ley por salida (y, si hace falta, por valor de la accion).
Variables de una fila: s = salida actual, u = entrada, a = salida anterior, v = entrada anterior, t = paso, t%2.. t%4. Todas empiezan en 0; -1 = no se sabe.
Leyes:  f  y = g(vars) + c  (copiar, lineal, dos o tres variables, con tope, 's[x+c]' = la entrada dice que salida mirar)
        t  y = G(TABLA[vars], b) + c  tabla nueva con las casillas integradas, o una PIEZA guardada de otro universo que se termina de rellenar
        c  condicion con dos ramas     s  una TABLA NUEVA decide entre dos leyes     o  la ley vieja (al reparar)
Todo se puntua igual: log evidencia + log probabilidad a priori de la forma. Se guardan varias leyes por salida y se predice con la mezcla."""
import math, re, sys, time, types, itertools as it
import numpy as np
from numba import njit
# el nucleo carga este archivo sin apuntarlo en sys.modules, y entonces la cache de numba falla en el segundo proceso: se le da un nombre fijo
__name__ = '_phi_enteros'; _yo = sys.modules[__name__] = types.ModuleType(__name__); _yo.np = np
W0 = dict(copia=.2, uno=.14, dos=.2, tres=.06, tope=.04, idx=.02, t1=.03, t2=.08, t3=.05, t4=.02, tG=.04, cond=.08, condT=.02, sel=.015, pz=.06, pzG=.03, azar=.04, vieja=.75)
def lse(x): x = np.asarray(x, float); m = x.max(); return float(m + np.log(np.exp(x - m).sum()))
# ---------- cuentas rapidas
@njit(cache=True)
def _cuenta(B, y, K):
    "H[ley, c] = aciertos de y = B + c (mod K); U = filas donde la ley no sabe"
    nb, n = B.shape; H = np.zeros((nb, K), np.int32); U = np.zeros(nb, np.int32)
    for b in range(nb):
        for t in range(n):
            v = B[b, t]
            if v < 0: U[b] += 1
            else:
                q = y[t] - v
                if q < 0: q += K
                H[b, q] += 1
    return H, U
@njit(cache=True)
def _evid(X, card, com, Y, K, lh, lm):
    "evidencia de una tabla nueva: R[transformacion de y, combinacion]; cada casilla usada se promedia sobre sus K valores"
    nc, k = com.shape; n = X.shape[1]; d = lh - lm; R = np.zeros((Y.shape[0], nc)); ex = np.exp(-d * np.arange(n + 1.)); mx = 1
    for c in range(nc):
        z = 1
        for j in range(k): z *= card[com[c, j]] + 1
        mx = max(mx, z)
    C = np.zeros((mx, K), np.int32); N = np.zeros(mx, np.int32); cel = np.zeros(n, np.int64); us = np.zeros(n, np.int64)
    for c in range(nc):
        for t in range(n):
            q = 0
            for j in range(k): x = X[com[c, j], t]; q = q * (card[com[c, j]] + 1) + (x if x >= 0 else card[com[c, j]])
            cel[t] = q
        for f in range(Y.shape[0]):
            nu = 0; r = 0.
            for t in range(n):
                if Y[f, t] < 0: r -= np.log(K); continue
                q = cel[t]
                if N[q] == 0: us[nu] = q; nu += 1
                N[q] += 1; C[q, Y[f, t]] += 1
            for i in range(nu):
                q = us[i]; m = 0; z = 0.
                for v in range(K): m = max(m, C[q, v])
                for v in range(K): z += ex[m - C[q, v]]; C[q, v] = 0
                r += N[q] * lm + m * d + np.log(z / K); N[q] = 0
            R[f, c] = r
    return R
@njit(cache=True)
def _evidG(X, card, com, b, y, op, K, lh, lm):
    "lo mismo con y = G(tabla, b) y G = * max min, que no se pueden despejar"
    nc, k = com.shape; nb, n = b.shape; d = lh - lm; R = np.zeros((nb, nc)); mx = 1
    for c in range(nc):
        z = 1
        for j in range(k): z *= card[com[c, j]] + 1
        mx = max(mx, z)
    C = np.zeros((mx, K), np.int32); N = np.zeros(mx, np.int32); cel = np.zeros(n, np.int64); us = np.zeros(n, np.int64)
    for c in range(nc):
        for t in range(n):
            q = 0
            for j in range(k): x = X[com[c, j], t]; q = q * (card[com[c, j]] + 1) + (x if x >= 0 else card[com[c, j]])
            cel[t] = q
        for f in range(nb):
            nu = 0; r = 0.
            for t in range(n):
                w = b[f, t]
                if w < 0: r -= np.log(K); continue
                q = cel[t]
                if N[q] == 0: us[nu] = q; nu += 1
                N[q] += 1
                for v in range(K):
                    g = v * w % K if op == 0 else (max(v, w) % K if op == 1 else min(v, w))
                    if g == y[t]: C[q, v] += 1
            for i in range(nu):
                q = us[i]; m = 0; z = 0.
                for v in range(K): m = max(m, C[q, v])
                for v in range(K): z += np.exp(-d * (m - C[q, v])); C[q, v] = 0
                r += N[q] * lm + m * d + np.log(z / K); N[q] = 0
            R[f, c] = r
    return R
@njit(cache=True)
def _evidD(X, card, com, y, K):
    "salida al azar de verdad: cada casilla tiene sus propias frecuencias (Dirichlet 1/2)"
    nc, k = com.shape; n = X.shape[1]; R = np.zeros(nc)
    for c in range(nc):
        z = 1
        for j in range(k): z *= card[com[c, j]] + 1
        C = np.zeros((z, K)); N = np.zeros(z); r = 0.
        for t in range(n):
            q = 0
            for j in range(k): x = X[com[c, j], t]; q = q * (card[com[c, j]] + 1) + (x if x >= 0 else card[com[c, j]])
            r += np.log((C[q, y[t]] + .5) / (N[q] + .5 * K)); C[q, y[t]] += 1; N[q] += 1
        R[c] = r
    return R
@njit(cache=True)
def _evidC(X, card, com, y, Q, K, lh, lm):
    "mejor tabla nueva a cada lado de cada condicion: valor y cual"
    nq = Q.shape[0]; V = np.full((nq, 2), -1e18); A = np.zeros((nq, 2), np.int64)
    for q in range(nq):
        for l in range(2):
            i = np.flatnonzero(Q[q] == (l == 0)); r = _evid(X[:, i], card, com, y[i].reshape(1, -1), K, lh, lm)[0]; a = r.argmax(); V[q, l] = r[a]; A[q, l] = a
    return V, A
@njit(cache=True)
def _sel(X, card, com, L):
    "una tabla nueva decide, casilla a casilla, cual de dos leyes manda. L[ley, fila] = log prob. Devuelve por pareja la mejor tabla"
    nl, n = L.shape; V = np.full((nl, nl), -1e18); A = np.zeros((nl, nl), np.int64); nc, k = com.shape
    for c in range(nc):
        z = 1
        for j in range(k): z *= card[com[c, j]] + 1
        S = np.zeros((nl, z)); N = np.zeros(z, np.int64)
        for t in range(n):
            q = 0
            for j in range(k): x = X[com[c, j], t]; q = q * (card[com[c, j]] + 1) + (x if x >= 0 else card[com[c, j]])
            N[q] += 1
            for l in range(nl): S[l, q] += L[l, t]
        us = np.flatnonzero(N)
        for a in range(nl):
            for b in range(a):
                r = 0.
                for q in us: m = max(S[a, q], S[b, q]); d = m - min(S[a, q], S[b, q]); r += m - .6931471805599453 + (np.log1p(np.exp(-d)) if d < 30 else 0.)
                if r > V[a, b]: V[a, b] = r; A[a, b] = c
    return V, A
# ---------- la forma y las filas
OPS = ['+', '-', '*', 'max', 'min']; OP2 = OPS + ['r-']
def opera(o, x, y, K): return ((x + y) if o == '+' else (x - y) if o == '-' else (y - x) if o == 'r-' else x * y if o == '*' else np.maximum(x, y) if o == 'max' else np.minimum(x, y)) % K
def txt(o, x, y, K): return f'({x}+{y})%{K}' if o == '+' else f'({x}-{y})%{K}' if o == '-' else f'({y}-{x})%{K}' if o == 'r-' else f'({x}*{y})%{K}' if o == '*' else f'{o}({x},{y})%{K}'
class Forma:
    "que variables hay, desde donde empiezan y cuantos valores tienen"
    def __init__(s, E, forma):
        O = np.array([o for e in E for _, o in e], np.int64); s.lo = O.min(0); s.K = O.max(0) - s.lo + 1; s.M = O.shape[1]; s.ent = [tuple(x) for x in forma['entrada']]; s.D = len(s.ent); M, D = s.M, s.D
        s.lu = [int(a) if q else a for a, b, q in s.ent]; cu = [int(b) - int(a) + 1 if q else 0 for a, b, q in s.ent]                # 0 = mando real: solo vale para condiciones
        s.n = 2 * (M + D) + 4; s.card = np.array([*s.K, *cu, *s.K, *cu, 64, 2, 3, 4]); s.nom = [f's{j}' for j in range(M)] + [f'u{j}' for j in range(D)] + [f'a{j}' for j in range(M)] + [f'v{j}' for j in range(D)] + ['t', 't%2', 't%3', 't%4']; s.T = 2 * (M + D)
        s.lol = [int(x) for x in s.lo]; s.Kl = [int(x) for x in s.K]
    def ver(s, o): return tuple([min(max(int(x) - l, 0), k - 1) for x, l, k in zip(o, s.lol, s.Kl)])
    def mando(s, u): return tuple([int(x) - l if q[2] else x for x, l, q in zip(u or (), s.lu, s.ent)])
    def fila(s, o, u, a, v, t): return (*o, *u, *(a if a is not None else (-1,) * s.M), *(v if v is not None else (-1,) * s.D), min(t, 63), t % 2, t % 3, t % 4)
    def tabla(s, E, L=None):
        "L: la misma historia sin el ruido de mirar; de ahi salen las causas, y de E lo que se vio"
        F, Y = [], []
        for e, l in zip(E, L or E):
            o, a, v = s.ver(l[0][1]), None, None
            for t, (u, y) in enumerate(e[1:]): u = s.mando(u); F.append(s.fila(o, u, a, v, t)); Y.append(s.ver(y)); a, v, o = o, u, s.ver(l[t + 1][1])
        s.filas = F; return np.array(F, float).T.reshape(s.n, -1), np.array(Y, np.int64).T.reshape(s.M, -1)
class Bloques:
    "catalogo de leyes sin tabla: matriz de valores, precio de cada una y como escribirla"
    def __init__(s): s.B, s.lp, s.fam, s.tx, s.ini, s.n = [], [], [], [], [], 0
    def mete(s, B, lp, fam, tx):
        if len(B): s.B.append(np.asarray(B, np.int8)); s.lp.append(np.broadcast_to(lp, len(B)).astype(float)); s.fam.append(fam); s.tx.append(tx); s.ini.append(s.n); s.n += len(B)
    def cierra(s): s.B = np.concatenate(s.B); s.lp = np.concatenate(s.lp); return s
    def cual(s, i): k = int(np.searchsorted(s.ini, i, 'right')) - 1; return s.fam[k], s.tx[k](i - s.ini[k])
class Pieza:
    "tabla comprobada: verosimilitud de cada valor en cada casilla; varios universos la van completando"
    def __init__(s, L, usos=1., de=None): s.L, s.usos, s.de = L, usos, de; s.fija()                # de: salida de este mismo universo de la que viene
    def fija(s): z = np.exp(s.L - s.L.max(-1, keepdims=True)); z /= z.sum(-1, keepdims=True); s.tab = np.where(z.max(-1) > .8, z.argmax(-1), -1).astype(np.int8); s.sabe = float((s.tab >= 0).mean())
# ---------- leyes ya escritas
class Ley:
    "nodo que da, para una fila, la distribucion de la salida"
    def __init__(s, tipo, K, e, **o): s.tipo, s.K, s.e = tipo, K, e; s.__dict__.update(o); s.prepara()
    def __getstate__(s): return {k: v for k, v in s.__dict__.items() if k != 'g'}
    def __setstate__(s, d): s.__dict__.update(d); s.prepara()
    def __deepcopy__(s, m): return s
    def prepara(s):
        K, e = s.K, s.e; s.D = [[(1 - e) * (i == j) + e / K for i in range(K)] for j in range(K)] + [[1 / K] * K]                    # D[-1] = no se
        if s.tipo in 'fc':
            q = sorted({int(x) for x in re.findall(r'r\[(\d+)\]', s.ex)}); s.g = eval(f"lambda r: ({s.ex}) if {' and '.join(f'r[{i}]>=0' for i in q) or 'True'} else None", {'max': max, 'min': min, 'abs': abs, 'int': int})
    def dist(s, r):
        t = s.tipo
        if t == 'f': v = s.g(r); return s.D[-1] if v is None else s.D[(v + s.c) % s.K]
        if t == 't':
            if s.op and r[s.b] < 0: return s.D[-1]
            return s.casilla(tuple([r[i] for i in s.args]), r[s.b] if s.op else 0)
        if t == 'c': return (s.si if s.g(r) else s.no).dist(r)
        if t == 's': p = s.tab.get(tuple([r[i] for i in s.args]), .5); return [p * x + (1 - p) * y for x, y in zip(s.si.dist(r), s.no.dist(r))]
        if t == 'r': m = s.ramas.get(r[s.b]); return mezcla(m, r, s.K) if m else [.5 * (i == r[s.j]) + .5 / s.K for i in range(s.K)]
        if t == 'o': d = mezcla(s.vieja, r, s.K); return d[-s.c:] + d[:-s.c] if s.c else d
    def casilla(s, a, b):
        q = s.memo.get((a, b))
        if q is None:
            K = s.K; p = s.tab.get(a)
            if p is None: q = s.D[-1]
            else:
                q = [s.e / K] * K
                for v in range(K): q[(int(opera(s.op, v, b, K)) + s.c) % K if s.op else (v + s.c) % K] += (1 - s.e) * p[v]
            s.memo[(a, b)] = q
        return q
    def texto(s, N):
        n = lambda x: re.sub(r'r\[(\d+)\]', lambda m: N[int(m[1])], x); t = s.tipo
        if t == 'f': return n(s.ex) + (f'+{s.c}' if s.c else '')
        if t == 't': z = f"{'PIEZA' if s.pieza else 'AZAR' if s.fam == 'azar' else 'TABLA'}[{','.join(N[i] for i in s.args)}]"; return (txt(s.op, z, N[s.b], s.K) if s.op else z) + (f'+{s.c}' if s.c else '')
        if t == 'c': return f'si {n(s.ex)}: {s.si.texto(N)}; si no: {s.no.texto(N)}'
        if t == 's': return f"TABLA[{','.join(N[i] for i in s.args)}] decide: {s.si.texto(N)} | {s.no.texto(N)}"
        if t == 'r': return f'segun {N[s.b]}: ' + ' / '.join(f'{k}> {m[0][1].texto(N)}' for k, m in sorted(s.ramas.items()))
        return f'(como antes: {s.vieja[0][1].texto(N)})' + (f'+{s.c}' if s.c else '')
    def hijos(s): return [s.si, s.no] if s.tipo in 'cs' else [m[0][1] for m in s.ramas.values()] if s.tipo == 'r' else [m[1] for m in s.vieja[:1]] if s.tipo == 'o' else []
def mezcla(m, r, K):
    if len(m) == 1: return m[0][1].dist(r)
    d = [0.] * K
    for w, l in m:
        for i, x in enumerate(l.dist(r)): d[i] += w * x
    return d
# ---------- buscar la ley de una salida
class Buscador:
    def __init__(s, E, forma, memoria, fin, viejo=None):
        s.F = F = Forma(E, forma)
        if viejo is not None:                                                                                                           # al reparar se conservan los nombres de los valores
            G = viejo.F; hi = np.maximum(F.lo + F.K, G.lo + G.K); lo = np.minimum(F.lo, G.lo)
            if (lo == G.lo).all() and (hi == G.lo + G.K).all(): s.F = F = G
            else: viejo = None
        s.viejo = viejo; s.pj = (None, None); s.X, s.Y = F.tabla(E); s.filas = F.filas; s.n = s.X.shape[1]; s.fin = fin; s.mem = memoria; s.cat = {}; M, D = F.M, F.D; c = F.card; Z = [i for i in range(F.n) if c[i] > 1]
        s.vp = [i for i in Z if i < M + D]; s.vs = [i for i in Z if M + D <= i < F.T]; s.vt = [i for i in Z if i > F.T]; s.Xi = np.where(c[:, None] > 0, s.X, 0).astype(np.int64)
        s.tb = [i for i in Z if i != F.T and c[i] <= 16]; w = dict(W0); rec = memoria.get('rec', {}); tot = sum(rec.values()); s.pz = [p for p in memoria.get('piezas', [])]
        if not s.pz: w['pz'] = w['pzG'] = 0.
        s.w = {f: math.log((12 * v + rec.get(f, 0.)) / (12 + tot)) if v > 0 else -1e9 for f, v in w.items()}
        pr = [i for i in s.tb if i < M + D]; s.com = {}
        for k in (1, 2, 3): s.com[k] = np.array([q for q in it.combinations(s.tb, k) if sum(i >= M + D for i in q) <= max(1, 3 - k) and np.prod(c[list(q)].astype(float)) <= 1500], np.int64).reshape(-1, k)
        if len(s.com[3]) > 4000: s.com[3] = np.array([q for q in s.com[3] if max(q) < M + D][:6000], np.int64).reshape(-1, 3)
        s._conds()
    def queda(s): return s.fin - time.process_time()
    def _conds(s):
        F, X = s.F, s.X; Q, T = [], []; ent = [i for i in s.vp + s.vs + s.vt + [F.T] + [i for i in range(F.M, F.M + F.D) if F.card[i] == 0]]
        for i in ent:
            x = X[i]; c = F.card[i]; u = np.unique(x[x >= 0]); real = c == 0; w = np.quantile(u, np.linspace(0, 1, 42 if real else 14)[1:-1]) if (real or len(u) > 14) and len(u) else u[1:]
            for t in np.unique(w): t = float(t) if real else int(t); Q.append(x >= t); T.append((0, f'r[{i}]>={t!r}'))
            if not real and len(u) > 2 and i != F.T:
                for t in u[:14]: Q.append(x == t); T.append((1, f'r[{i}]=={int(t)}'))
        for i, j in it.combinations([i for i in s.vp if F.card[i] > 2][:10], 2): Q += [X[i] == X[j], X[i] > X[j]]; T += [(2, f'r[{i}]==r[{j}]'), (2, f'r[{i}]>r[{j}]')]
        s.Q = np.array(Q, bool).reshape(-1, s.n); s.Qt = [t for _, t in T]; g = np.array([a for a, _ in T], int); s.lq = np.log(np.array([.5, .25, .25]))[g] - np.log(np.bincount(g, minlength=3))[g] if len(g) else np.zeros(0)
    def _cat(s, K):
        "catalogo para salidas de K valores (se calcula una vez): basico y de tres variables"
        if K in s.cat: return s.cat[K]
        F, X, w = s.F, s.Xi, s.w; c = F.card; b = Bloques(); M, D = F.M, F.D; m0 = lambda V, *I: np.where(np.all([X[list(i)] >= 0 for i in I], 0), V % K, -1)
        v1 = s.vp + s.vs + [F.T] + s.vt; nt = len(v1); co = [a for a in (range(2, K) if K <= 12 else (2, 3, K - 1))]; r = lambda i: f'r[{i}]'
        b.mete(np.zeros((1, s.n)), w['uno'] - math.log(4), 'uno', lambda i: '0'); b.mete(m0(X[v1], v1), w['uno'] - math.log(2 * nt), 'uno', lambda i: r(v1[i]))
        L = [(a, i) for a in co for i in v1]
        if L: b.mete(m0(np.array([a * X[i] for a, i in L]), [i for _, i in L]), w['uno'] - math.log(4 * len(L)), 'uno', lambda q: f'{L[q][0]}*r[{L[q][1]}]%{K}')
        DV = [(d, i) for d in (2, 3) for i in v1 if c[i] > d]
        if DV: b.mete(m0(np.array([X[i] // d for d, i in DV]), [i for _, i in DV]), w['uno'] - math.log(8 * len(DV)), 'uno', lambda q: f'r[{DV[q][1]}]//{DV[q][0]}')
        v2 = s.vp + s.vs + s.vt + [F.T]; P = [(i, j) for a, i in enumerate(s.vp) for j in v2[a + 1:]]
        if len(P) > 700: P = [(i, j) for i, j in P if j < M + D][:900]
        if P:
            I, J = np.array(P).T; np_ = len(P)
            for o in OPS: b.mete(m0(opera(o, X[I], X[J], K), I, J), w['dos'] - math.log(8 * np_), 'dos', lambda q, o=o: txt(o, r(I[q]), r(J[q]), K))
            for o, f in (('==', X[I] == X[J]), ('>', X[I] > X[J]), ('<', X[I] < X[J])): b.mete(m0(f, I, J), w['dos'] - math.log(48 * np_), 'dos', lambda q, o=o: f'int(r[{I[q]}]{o}r[{J[q]}])')
            b.mete(m0(abs(X[I] - X[J]), I, J), w['dos'] - math.log(16 * np_), 'dos', lambda q: f'abs(r[{I[q]}]-r[{J[q]}])%{K}')
            cc = [(x, y) for x in range(1, K) for y in range(1, K)] if K <= 5 else [(x % K, y % K) for x in (1, 2, 3, -1, -2) for y in (1, 2, 3, -1, -2)]; cc = sorted(set(cc) - {(1, 1), (1, K - 1)})
            if cc and K > 2 and len(cc) * np_ < 20000: b.mete(np.concatenate([m0(x * X[I] + y * X[J], I, J) for x, y in cc]), w['dos'] - math.log(8 * np_ * len(cc)), 'dos', lambda q: f'({cc[q // np_][0]}*r[{I[q % np_]}]+{cc[q // np_][1]}*r[{J[q % np_]}])%{K}')
        # con tope: no da la vuelta
        if K > 2:
            C = [(i, 1, k) for i in v1 for k in (-3, -2, -1, 1, 2, 3) if abs(k) < K]; b.mete(np.array([np.where(X[i] >= 0, np.clip(X[i] + k, 0, K - 1), -1) for i, _, k in C]), w['tope'] - math.log(2 * len(C)), 'tope', lambda q: f'max(0,min({K - 1},r[{C[q][0]}]+{C[q][2]}))')
            C2 = [(i, g, j, k) for i in s.vp for j in s.vp if i != j for g in (1, -1) for k in (-2, -1, 0, 1, 2)]
            if C2 and len(C2) < 6000: b.mete(np.array([np.clip(X[i] + g * X[j] + k, 0, K - 1) for i, g, j, k in C2]), w['tope'] - math.log(2 * len(C2)), 'tope', lambda q: f'max(0,min({K - 1},r[{C2[q][0]}]{"+" if C2[q][1] > 0 else "-"}r[{C2[q][2]}]+{C2[q][3]}))')
        # la entrada (o el estado) dice que salida mirar
        if M > 2:
            C3 = [(i, k) for i in s.vp for k in range(M)]; S = X[:M]; b.mete(np.array([np.take_along_axis(S, ((X[i] + k) % M)[None], 0)[0] % K for i, k in C3]).reshape(-1, s.n), w['idx'] - math.log(max(1, len(C3))), 'idx', lambda q: f'r[(r[{C3[q][0]}]+{C3[q][1]})%{M}]%{K}')
        b.cierra(); t = Bloques()
        # tres variables: (x op y) op z
        q = list(it.combinations(s.vp, 2)); z = s.vp + (s.vs + s.vt if len(s.vp) <= 10 else [])
        if q and len(q) * len(z) * 30 < 120000 and len(z) > 2:
            I3, J3 = np.array(q).T; Zs = np.array(z); A = np.concatenate([opera(o, X[I3], X[J3], K) for o in OPS]); nz = len(z); nq = len(q); lp = w['tres'] - math.log(len(A) * nz * 6)
            for o in OP2:
                V = np.where(X[Zs][None] >= 0, opera(o, A[:, None], X[Zs][None], K), -1).reshape(-1, s.n)
                t.mete(V, lp, 'tres', lambda k, o=o: txt(o, txt(OPS[k // nz // nq], r(I3[k // nz % nq]), r(J3[k // nz % nq]), K), r(z[k % nz]), K))
            t.cierra()
        else: t = None
        # piezas de otros universos en cada colocacion posible, solas y dentro de otra ley
        p = []; N = []; U = []; args = s.vp + s.vs; tu = sum(q.usos for q in s.pz) or 1.
        for h, q in enumerate(s.pz):
            if q.L.shape[-1] != K: continue
            nd = q.L.ndim - 1; ok = [[i for i in args if c[i] == q.L.shape[j]] for j in range(nd)]; pl = [a for a in it.product(*ok) if len(set(a)) == nd and sum(i >= M + D for i in a) <= 1] if np.prod([len(a) for a in ok], dtype=float) < 2e5 else []
            if len(pl) > 4000: pl = [a for a in pl if max(a) < M + D][:4000]
            if not pl: continue
            a = np.array(pl); V = q.tab[tuple(np.maximum(X[a[:, j]], 0) for j in range(nd))]; p.append(np.where(np.all([X[a[:, j]] >= 0 for j in range(nd)], 0), V, -1)); N += [(h, x) for x in pl]; U.append(np.full(len(pl), math.log(q.usos / tu / len(pl))))
        s.cat[K] = (b, t, (np.concatenate(p).astype(np.int8), N, np.concatenate(U)) if p else None); return s.cat[K]
    def ajenas(s, p):
        "piezas que no salieron de esta misma salida: usarlas seria contar dos veces los mismos datos"
        if p is None or s.pj[0] == (s.j, id(p)): return s.pj[1] if p is not None else None
        ok = np.array([s.pz[h].de != s.j for h, _ in p[1]]); q = p if ok.all() else (p[0][ok], [x for x, v in zip(p[1], ok) if v], p[2][ok]) if ok.any() else None; s.pj = ((s.j, id(p)), q); return q
    # ---------- una hoja: la mejor ley para unas filas
    def verdad(s, H, U, n, c0=.5):
        K = s.K; lc = np.full(K, math.log((1 - c0) / (K - 1)) if K > 1 else 0.); lc[0] = math.log(c0); return H * s.lh + (n - H - U[:, None]) * s.lm - U[:, None] * math.log(K) + lc
    def anota(s, h, V, lp, haz, k=6):
        "guarda las k mejores de una familia"
        f = (V + lp).ravel() if not np.isscalar(V) else np.array([V + lp]); q = np.argpartition(-f, k - 1)[:k] if len(f) > k else range(len(f))
        for i in q: h['L'].append((float(f[i]), (haz, int(i))))
        h['L'].sort(key=lambda a: -a[0]); del h['L'][12:]
    def techo(s, h, fam, n): return h['L'] and h['L'][0][0] >= len(h['f']) * s.lh + s.w[fam] - math.log(max(n, 1)) - 1.                 # ni acertandolo todo ganaria
    def nivel(s, h, k):
        f = h['f']; n = len(f); K = s.K; y = s.Y[s.j][f]; b, t, p = s._cat(K); p = s.ajenas(p); X = s.Xi[:, f]; card = s.F.card; j = s.j; lh, lm = s.lh, s.lm; w = s.w; h['k'] = k
        if k == 0:
            B = b.B[:, f]; H, U = _cuenta(B, y, K); V = s.verdad(H, U, n); h['V'] = V; h['B'] = B; h['H'] = H; lp = b.lp[:, None]; s.anota(h, V, lp, ('f', b), 8)
            r = int(((s.Xi[j][f]) == y).sum()); h['L'].append((r * lh + (n - r) * lm + w['copia'], ('copia', 0)))
            if s.viejo is not None: v = s.oy[f][None]; H, U = _cuenta(v, y, K); s.anota(h, s.verdad(H, U, n, .97), w['vieja'], ('o',), 2)
            if p is not None: H, U = _cuenta(p[0][:, f], y, K); s.anota(h, s.verdad(H, U, n), (w['pz'] + p[2])[:, None], ('p', p), 6)
            for q in (1, 2, 3):
                if len(s.com[q]) and not s.techo(h, f't{q}', len(s.com[q])) and (q < 3 or s.queda() > .05): s.anota(h, _evid(X, card, s.com[q], y[None], K, lh, lm)[0], w[f't{q}'] - math.log(len(s.com[q])), ('t', s.com[q], None, 0), 4)
            for q in (0, 1, 2):
                C = s.com[q] if q else np.zeros((1, 0), np.int64)
                if len(C) and not s.techo(h, 'azar', 3 * len(C)): s.anota(h, _evidD(X, card, C, y, K), w['azar'] - math.log(3 * len(C)), ('d', C), 2)
        elif k == 1:
            bs = [i for i in s.vp + s.vs if card[i] <= 64]; com = np.concatenate([np.pad(s.com[1], ((0, 0), (0, 1)), constant_values=-9), s.com[2]]) if len(s.com[2]) else None
            if p is not None and bs and s.queda() > .05 and not s.techo(h, 'pzG', 6 * len(bs)):
                P = p[0][:, f]; q = np.arange(len(P)); q = q if len(P) * len(bs) * 6 * n < 6e7 else q[np.argsort(-p[2])[:int(6e7 / len(bs) / 6 / n)]]; xb = X[bs]
                for o in OP2:
                    if s.queda() < .04: break
                    V = np.where((P[q][:, None] >= 0) & (xb[None] >= 0), opera(o, P[q].astype(np.int16)[:, None], xb[None].astype(np.int16), K), -1).reshape(-1, n).astype(np.int8); H, U = _cuenta(V, y, K)
                    s.anota(h, s.verdad(H, U, n), (np.repeat(p[2][q], len(bs)) + w['pzG'] - math.log(6 * len(bs)))[:, None], ('pG', p, q, bs, o), 4)
            if com is not None and bs and s.queda() > .05 and not s.techo(h, 'tG', 6 * len(bs) * len(s.com[2])):
                xb = X[bs]; no = xb < 0; lp = w['tG'] - math.log(6 * len(bs) * len(s.com[2])); C = s.com[2]
                YY = np.concatenate([np.where(no, -1, (y - xb) % K), np.where(no, -1, (y + xb) % K), np.where(no, -1, (xb - y) % K)]); R = _evid(X, card, C, YY[:2 * len(bs)], K, lh, lm); s.anota(h, R, lp, ('t', C, bs, ('+', '-')), 4)
            if t is not None and s.queda() > .05 and not s.techo(h, 'tres', t.n): H, U = _cuenta(t.B[:, f], y, K); s.anota(h, s.verdad(H, U, n), t.lp[:, None], ('f', t), 6)
            if len(s.Q) and not s.techo(h, 'cond', 8 * len(s.Q)):
                Q = s.Q[:, f]; m = Q.sum(1); ok = np.flatnonzero((m > 1) & (m < n - 1)); 
                if len(ok): _, i = np.unique(Q[ok], axis=0, return_index=True); ok = ok[np.sort(i)]
                g = np.argsort(-(b.lp + h['H'].max(1) * .2))[:max(60, min(1500, 9000 // K))]; h['g'] = g
                if len(ok):
                    Q = Q[ok].astype(np.float32); B = h['B'][g]; m = Q.sum(1); lc = np.full(K, math.log(.5 / max(1, K - 1))); lc[0] = math.log(.5)
                    A = ((B[:, None, :] + np.arange(K)[None, :, None]) % K == y) & (B[:, None, :] >= 0); A = A.reshape(-1, n).astype(np.float32); pl = (b.lp[g][:, None] + lc).ravel().astype(np.float32)
                    if s.viejo is not None: A = np.vstack([A, (s.oy[f] == y)[None]]); pl = np.append(pl, w['vieja']).astype(np.float32)
                    A = np.vstack([A, (X[j] == y)[None]]).astype(np.float32); pl = np.append(pl, w['copia']).astype(np.float32); HT = A @ Q.T; HF = A.sum(1)[:, None] - HT; d = lh - lm
                    HT = HT * np.float32(d) + pl[:, None]; HF = HF * np.float32(d) + pl[:, None]; i1, i0 = HT.argmax(0), HF.argmax(0); r = np.arange(len(ok)); h['c'] = (ok, HT[i1, r] + m * lm, HF[i0, r] + (n - m) * lm, i1, i0)
                    s.anota(h, h['c'][1] + h['c'][2], w['cond'] + s.lq[ok], ('c', h['c'], g, b), 5)
            if K > 2 and com is not None and bs and not s.techo(h, 'tG', 6 * len(bs) * len(s.com[2])):
                xb = X[bs]; no = xb < 0; C = s.com[2]; lp = w['tG'] - math.log(6 * len(bs) * len(C))
                for q, o in enumerate(('*', 'max', 'min')):
                    if s.queda() > .1: s.anota(h, _evidG(X, card, C, np.where(no, -1, xb % K), y, q, K, lh, lm), lp, ('t', C, bs, (o,)), 3)
        else:
            if 'c' in h and s.queda() > .1 and not s.techo(h, 'condT', len(s.Q)):
                ok, a1, a0, i1, i0 = h['c']; C = next((C for C in (s.com[3][np.prod(card[s.com[3]], 1) <= 20], s.com[2][np.prod(card[s.com[2]], 1) <= 40], s.com[1]) if len(C)), s.com[1])
                if len(ok) * len(C) * n > 6e7: ok = ok[:0]
                if len(ok) and len(C):
                    VT, AT = _evidC(X, card, C, y, s.Q[ok][:, f], K, lh, lm); lt = w['t2'] - math.log(len(C)); VT = VT + lt
                    if p is not None and s.queda() > .1:                                                                                   # y una pieza conocida en una rama
                        A = (((p[0][:, f][:, None] + np.arange(K)[None, :, None]) % K == y) & (p[0][:, f][:, None] >= 0)); A = A.reshape(-1, n)
                        if A.shape[0] < 30000: Q = s.Q[ok][:, f].astype(np.float32); A = A.astype(np.float32); u = np.repeat(w['pz'] + p[2], K) - math.log(K); HT = A @ Q.T; HF = A.sum(1)[:, None] - HT; HT = HT * (lh - lm) + u[:, None]; HF = HF * (lh - lm) + u[:, None]; m = Q.sum(1); h['cp'] = (HT.argmax(0), HF.argmax(0)); VP = np.stack([HT.max(0) + m * lm, HF.max(0) + (n - m) * lm], 1)
                        else: VP = np.full(VT.shape, -1e18)
                    else: VP = np.full(VT.shape, -1e18)
                    lp = w['condT'] + s.lq[ok]; T = [a1, VT[:, 0], VP[:, 0]]; N = [a0, VT[:, 1], VP[:, 1]]; mx = [(x, z) for x in range(3) for z in range(3) if x or z]
                    s.anota(h, np.stack([T[x] + N[z] for x, z in mx]), lp[None], ('cT', h['c'], h['g'], b, C, AT, h.get('cp'), p, mx, ok), 5)
            C = np.concatenate([s.com[2]]) if len(s.com[2]) else s.com[1]; C = C[np.prod(card[C], 1) <= 64]
            if len(C) and s.queda() > .1 and not s.techo(h, 'sel', len(C)):
                V = h['V'] + b.lp[:, None]; q = np.argsort(-V.ravel())[:60]; u = {}
                for i in q: x = (h['B'][i // K] + i % K) % K == y; u.setdefault(x.tobytes(), (i, x))
                u = list(u.values())[:28]; I = np.array([i for i, _ in u]); L = np.where(np.array([x for _, x in u]), lh, lm); R, A = _sel(X, card, C, L.astype(float)); lc = np.where(I % K == 0, math.log(.5), math.log(.5 / max(1, K - 1))); lp = b.lp[I // K] + lc
                s.anota(h, R, lp[:, None] + lp[None] + w['sel'] - math.log(len(C)), ('s', C, A, I, b), 3)
            if len(s.com[3]) and s.queda() > .1:                                                                                              # tablas de 4 y 5 variables, creciendo desde las mejores de 3
                R = _evid(X, card, s.com[3], y[None], K, lh, lm)[0]; T = [tuple(s.com[3][i]) for i in np.argsort(-R)[:12]]
                for k4 in (4, 5):
                    C = sorted({tuple(sorted((*a, i))) for a in T for i in s.tb if i not in a and i < s.F.M + s.F.D and np.prod(card[list(a)]) * card[i] <= max(32, n)})
                    if not C or s.queda() < .05: break
                    C = np.array(C, np.int64); R = _evid(X, card, C, y[None], K, lh, lm)[0]; s.anota(h, R, w['t4'] - math.log(math.comb(len(s.tb), k4)), ('t', C, None, 0), 3); T = [tuple(C[i]) for i in np.argsort(-R)[:12]]
    # ---------- escribir la ley elegida
    def tab(s, f, args, op=None, b=0, c=0, pz=None):
        K = s.K; X = s.Xi[:, f]; y = s.Y[s.j][f]; d = s.lh - s.lm; T = {}; v = np.arange(K)
        if pz is not None:
            for a in np.argwhere(pz.tab >= 0): T[tuple(int(x) for x in a)] = np.clip(pz.L[tuple(a)] - pz.L[tuple(a)].max(), -6, 0)
        A = X[list(args)].T.tolist(); 
        for i in range(len(f)):
            if op and X[b, i] < 0: continue
            g = ((opera(op, v, X[b, i], K) if op else v) + c) % K == y[i]; a = tuple(A[i]); T[a] = T.get(a, 0.) + d * g
        L = T; P = {}
        for a, x in T.items(): z = np.exp(x - x.max()); P[a] = (z / z.sum()).tolist()
        return Ley('t', K, s.e, args=tuple(int(i) for i in args), op=op, b=int(b), c=int(c), tab=P, logs=L, memo={}, pieza=pz is not None, fam=('pzG' if op else 'pz') if pz is not None else ('tG' if op else f't{min(4, len(args))}'))
    def formula(s, b, i): fam, x = b.cual(i // s.K); return Ley('f', s.K, s.e, ex=x, c=int(i % s.K), fam=fam)
    def rama(s, i, g, b):
        n = len(g) * s.K
        if i < n: return s.formula(b, int(g[i // s.K]) * s.K + i % s.K)
        return Ley('o', s.K, s.e, vieja=s.viejo.leyes[s.j], c=0, fam='vieja') if s.viejo is not None and i == n else Ley('f', s.K, s.e, ex=f'r[{s.j}]', c=0, fam='copia')
    def escribe(s, f, q):
        h, i = q; K = s.K; t = h[0]
        if h == 'copia': return Ley('f', K, s.e, ex=f'r[{s.j}]', c=0, fam='copia')
        if t == 'f': return s.formula(h[1], i)
        if t == 'o': return Ley('o', K, s.e, vieja=s.viejo.leyes[s.j], c=int(i), fam='vieja')
        if t == 'p': k, a = h[1][1][i // K]; return s.tab(f, a, c=i % K, pz=s.pz[k])
        if t == 'pG': _, p, q2, bs, o = h; k, a = p[1][q2[i // K // len(bs)]]; return s.tab(f, a, o, bs[i // K % len(bs)], i % K, s.pz[k])
        if t == 't':
            _, C, bs, ops = h
            if bs is None: return s.tab(f, C[i])
            m = i // len(C); return s.tab(f, C[i % len(C)], ops[m // len(bs)] , bs[m % len(bs)])
        if t == 'd':
            a = h[1][i].tolist(); T = {}
            for q in f: r = s.filas[q]; T.setdefault(tuple(r[x] for x in a), [.5] * K)[int(s.Y[s.j][q])] += 1
            return Ley('t', K, 0., args=tuple(a), op=None, b=0, c=0, tab={x: [z / sum(v) for z in v] for x, v in T.items()}, memo={}, pieza=False, fam='azar')
        if t == 'c': _, (ok, _, _, i1, i0), g, b = h; return Ley('c', K, s.e, ex=s.Qt[ok[i]], si=s.rama(i1[i], g, b), no=s.rama(i0[i], g, b), fam='cond')
        if t == 'cT':
            _, (_, _, _, i1, i0), g, b, C, AT, cp, p, mx, ok = h; m, i = divmod(i, len(ok)); m = mx[m]; Q = s.Q[ok[i]][f]; o = []
            for l, (z, ii) in enumerate(((m[0], i1), (m[1], i0))):
                ff = f[Q == (l == 0)]
                if z == 0: o.append(s.rama(ii[i], g, b))
                elif z == 1: o.append(s.tab(ff, C[AT[i, l]]))
                else: k, a = p[1][cp[l][i] // K]; o.append(s.tab(ff, a, c=cp[l][i] % K, pz=s.pz[k]))
            return Ley('c', K, s.e, ex=s.Qt[ok[i]], si=o[0], no=o[1], fam='condT')
        if t == 's':
            _, C, A, I, b = h; x, z = divmod(i, len(I)); si, no = s.formula(b, int(I[x])), s.formula(b, int(I[z])); y = s.Y[s.j][f]; a = C[A[x, z]]; T = {}
            for k in range(len(f)): r = s.Xi[:, f[k]].tolist(); T.setdefault(tuple(r[q] for q in a), []).append(math.log(si.dist(r)[y[k]] / no.dist(r)[y[k]]))
            return Ley('s', K, s.e, args=tuple(int(q) for q in a), tab={k: 1 / (1 + math.exp(-max(-30, min(30, sum(v))))) for k, v in T.items()}, si=si, no=no, fam='sel')
    # ---------- salida entera: con o sin reparto por accion
    def salida(s, j, e, tope):
        F = s.F; s.j, s.e = j, e; s.K = K = F.Kl[j]
        if K == 1: s.precio, s.duda = 0., 0.; return 0., [(1., Ley('f', 1, e, ex='0', c=0, fam='uno'))], 1.
        s.lh, s.lm = math.log(1 - e + e / K), math.log(e / K); fin, s.fin = s.fin, min(s.fin, tope); todo = np.arange(s.n)
        if s.viejo is not None: s.oy = np.array([max(range(K), key=d.__getitem__) for d in (mezcla(s.viejo.leyes[j], r, K) for r in s.filas)], np.int8)
        c = F.card; hoja = lambda f: dict(f=f, L=[]); en = [i for i in s.vp if i >= F.M and c[i] <= 16]; ot = [i for i in s.vp + s.vt if (i < F.M or i > F.T) and c[i] <= 8]
        R = [[math.log(.45), None, [hoja(todo)], [None]]]
        for g, w in ((en, .45), (ot, .1)):
            for i in g: v = np.unique(s.Xi[i]); R.append([math.log(w / len(g)) - .0, i, [hoja(np.flatnonzero(s.Xi[i] == x)) for x in v], [int(x) for x in v]])
        nota = lambda r: r[0] + sum(lse([a for a, _ in h['L']]) for h in r[2])
        ab = lambda r: any(len(h['f']) > 6 and h['L'][0][0] < len(h['f']) * s.lh + math.log(.2) - 9 for h in r[2]); vivo = []                       # ab: aun se puede mejorar
        def hondo(k, m):
            vivo.sort(key=lambda r: -nota(r))
            for r in [r for r in vivo if r is R[0]] * (k == 1) + [r for r in vivo if r is not R[0] or k == 2][:m - (k == 1)]:
                if nota(r) < nota(vivo[0]) - 12 * len(vivo[0][2]) and r[1] in ot: continue
                for h in r[2]:
                    if len(h['f']) > 6 and s.queda() > .03 and h['k'] < k and h['L'][0][0] < len(h['f']) * s.lh + math.log(.2) - 9: s.nivel(h, k)
        for g in ([r for r in R if r[1] not in ot], [r for r in R if r[1] in ot]):                                                         # primero la salida entera y por accion; el reparto por estado o por reloj, solo si hace falta
            for r in g:
                if vivo and (s.queda() < .02 or r[1] in ot and not all(ab(q) for q in vivo)): continue
                for h in r[2]: s.nivel(h, 0)
                vivo.append(r)
            hondo(1, 3)
        hondo(2, 2); R = vivo
        R.sort(key=lambda r: -nota(r)); z = nota(R[0]); o = []
        for r in R[:3]:
            g = nota(r) - z
            if g < -7: break
            H = []
            for h in r[2]:
                m = h['L'][0][0]; q = [(a - m, x) for a, x in h['L'][:6] if a > m - 6]; t = sum(math.exp(a) for a, _ in q); H.append([(math.exp(a) / t, s.escribe(h['f'], x)) for a, x in q])
            if r[1] is None: o += [(math.exp(g) * a, l) for a, l in H[0]]
            else: o.append((math.exp(g), Ley('r', K, e, b=r[1], j=j, ramas=dict(zip(r[3], H)), fam='rama')))
        t = sum(a for a, _ in o); o = sorted([(a / t, l) for a, l in o], key=lambda a: -a[0]); s.fin = fin; y = s.Y[j]; P = [mezcla(o, r, K) for r in s.filas]; ac = float(np.mean([max(range(K), key=p.__getitem__) == v for p, v in zip(P, y)])); s.precio = -(z - (ac * s.n * s.lh + (1 - ac) * s.n * s.lm)) / math.log(2)
        # duda propia de la ley: las observaciones que costo elegirla no cuentan como comprobacion (regla de Laplace con lo que queda)
        libres = max(.15 * s.n, s.n - max(0., s.precio) / math.log2(K)); s.duda = max(0., min(.5, 1 / (libres + 2))); return z, o, ac
# ---------- modelo
class Modelo:
    def __init__(s, F, leyes, bits, filtra=False, mem=None, duda=None): s.duda = duda or [0.] * len(leyes); s.F, s.leyes, s.bits, s.filtra, s.mem = F, leyes, float(max(1., bits)), filtra, mem; s.memo = {}
    def inicia(s, o): return (s.F.ver(o), None, None, 0, False)
    def dists(s, z, u):
        r = s.F.fila(z[0], s.F.mando(u), z[1], z[2], z[3]); D = s.memo.get(r)
        if D is None:
            D = [[(1 - q) * x + q / k for x in mezcla(m, r, k)] for m, k, q in zip(s.leyes, s.F.Kl, s.duda)]
            if len(s.memo) < 20000: s.memo[r] = D
        return D
    def predice(s, z, u): return tuple([d.index(max(d)) + l for d, l in zip(s.dists(z, u), s.F.lol)])
    def logp(s, z, u, o):
        r = 0.
        for d, x, l, k in zip(s.dists(z, u), o, s.F.lol, s.F.Kl): i = int(x) - l; r += math.log(.999 * d[i] + 1e-6) if 0 <= i < k else math.log(1e-3 / 64)                   # una milesima para valores nunca vistos
        return max(-30., r)
    def avanza(s, z, u, o):
        v = s.F.ver(o); mal = False
        if s.filtra:                                                                                                                       # el ruido esta en lo que se ve, no en el mundo: si a lo visto solo le queda el ruido, manda la ley
            w = tuple([d.index(max(d)) if max(d) > .6 and d[x] <= (1.5 * m[0][1].e + q) / k else x for d, x, m, k, q in zip(s.dists(z, u), v, s.leyes, s.F.Kl, s.duda)]); mal = w != v
            if not (mal and z[4]): v = w                                                                                                   # dos choques seguidos: el equivocado era el estado que yo creia, no el ojo
        return (v, z[0], s.F.mando(u), z[3] + 1, mal)
    def texto(s):
        F = s.F; b = [*F.lol, *[a if q[2] else 0 for a, q in zip(F.lu, F.ent)]] * 2 + [0] * 4; N = [f'({n}{-x:+d})' if x else n for n, x in zip(F.nom, b)]
        return ' ; '.join(f"s{j}'{-F.lol[j]:+d} = " * bool(F.lol[j]) + f"s{j}' = " * (not F.lol[j]) + m[0][1].texto(N) for j, m in enumerate(s.leyes)) + (' (ruido solo al mirar)' if s.filtra else '')
def pasa(m, E):
    r = 0.
    for e in E:
        z = m.inicia(e[0][1])
        for u, o in e[1:]: r += m.logp(z, u, o); z = m.avanza(z, u, o)
    return r
def limpia(m, E):
    "la historia como la veria quien quita el ruido de mirar"
    o = []
    for e in E:
        z = m.inicia(e[0][1]); f = [e[0]]
        for u, y in e[1:]: z = m.avanza(z, u, y); f.append((u, tuple(a + l for a, l in zip(z[0], m.F.lol))))
        o.append(f)
    return o
def _junta(L, p):
    "guarda una tabla: si ya habia una igual salvo orden de huecos, signo o desplazamiento, la completa"
    nd = L.ndim - 1; K = L.shape[-1]; m = (0., None)
    a = Pieza(L)
    for q in p:
        if sorted(q.L.shape[:-1]) != sorted(L.shape[:-1]) or q.L.shape[-1] != K or q.L.ndim != L.ndim: continue
        for per in it.permutations(range(nd)):
            t = a.tab.transpose(per)
            if t.shape != q.tab.shape: continue
            ok = (t >= 0) & (q.tab >= 0); n = ok.sum()
            if n < max(4, .2 * t.size): continue
            for sg in (1, -1):
                d = np.bincount((q.tab[ok].astype(int) - sg * t[ok]) % K, minlength=K); c = int(d.argmax())
                if d[c] / n >= .9 and d[c] * math.log(K) > m[0]: m = (d[c] * math.log(K), (q, per, sg, c))
    if m[1] is None: p.append(a); return
    q, per, sg, c = m[1]; T = L.transpose((*per, nd)); v = np.arange(K); q.L = np.clip(q.L + T[..., (sg * (v - c)) % K], -40, None); q.L -= q.L.max(-1, keepdims=True); q.usos += 1; q.fija()
class Enteros:
    nombre = 'enteros'
    def aplica(s, forma): return len(forma['salida']) > 0 and all(t == 'entero' for t in forma['salida'])
    def ajusta(s, E, forma, memoria, segundos, viejo=None):
        t0 = time.process_time(); fin = t0 + .72 * min(segundos, 1.6); E = [e for e in E if len(e) > 1]
        if not E or max(np.ptp([o for e in E for _, o in e], axis=0)) > 63 or sum(len(e) - 1 for e in E) < 4: return []
        E = E[-150:]; b = Buscador(E, forma, memoria, fin, viejo); M = b.F.M; e0 = memoria.get('e', .03); R = {}
        def vuelta(js, e, hasta):
            for i, j in enumerate(js):
                q = b.queda()
                if q < .02 and j in R: break
                ee = e if np.isscalar(e) else e[j]; z, l, ac = b.salida(j, ee, time.process_time() + max(.03, (hasta - time.process_time()) / (len(js) - i)))
                if j not in R or z > R[j][0]: R[j] = (z, l, ac, ee, b.precio, b.duda)
        vuelta(range(M), e0, t0 + .62 * (fin - t0))
        # segunda vuelta: con el ruido medido y con las tablas que otra salida acaba de descubrir
        s_e = {j: min(.4, max(.003, (1 - R[j][2]) * b.F.Kl[j] / max(1, b.F.Kl[j] - 1) + .3 / b.n)) for j in R}; med = float(np.median(list(s_e.values()))); nuevas = []
        for j in R:
            for l in _tablas(R[j][1][0]):
                T = _densa(l, b.F)
                if T is not None and Pieza(T).sabe > .5: nuevas.append(Pieza(T, 1., j))
        L = [j for j in R if b.F.Kl[j] > 1 and (not .5 < s_e[j] / R[j][3] < 2 or nuevas and len(nuevas) < 30 and any(_tablas(m) for m in R[j][1][:1]))]; L.sort(key=lambda j: R[j][2])
        if L and b.queda() > .08:
            if nuevas: b.pz = b.pz + nuevas; b.cat = {}; b.w['pz'] = max(b.w['pz'], math.log(.06)); b.w['pzG'] = max(b.w['pzG'], math.log(.02))
            vuelta(L, s_e, t0 + .8 * (fin - t0))
        def monta():
            ley = [R[j][1] for j in range(M)]; bits = sum(R[j][4] for j in range(M)); return Modelo(b.F, ley, bits, False, memoria, [R[j][5] for j in range(M)]), Modelo(b.F, ley, bits + 1, True, memoria, [R[j][5] for j in range(M)])
        m, mf = monta(); o = [m]
        if min(R[j][2] for j in R) < .995:
            pm, pf = pasa(m, E), pasa(mf, E)
            if pf > pm + 2:                                                                                                                 # el ruido esta en la mirada: se limpia la historia y se vuelve a buscar una vez
                o.insert(0, mf)
                if b.queda() > .1:
                    Q = dict(R); b.X, b.Y = b.F.tabla(E, limpia(mf, E)); b.filas = b.F.filas; b.Xi = np.where(b.F.card[:, None] > 0, b.X, 0).astype(np.int64); b.cat = {}; b._conds(); js = sorted([j for j in R if b.F.Kl[j] > 1 and R[j][2] < .995], key=lambda j: R[j][2])
                    ee = {j: max(.003, .6 * s_e[j]) for j in R}
                    for j in js: R.pop(j)
                    vuelta(js, ee, fin); m2, mf2 = monta()
                    if pasa(mf2, E) > pf: o.insert(0, mf2); m = m2
                    else: R = Q
        ley = [R[j][1] for j in range(M)]; bits = m.bits
        # leyes enteras alternativas: cambiar la salida mas dudosa. Sirven para que el nucleo elija donde discrepan
        alt = sorted([(ley[j][1][0] / ley[j][0][0], j) for j in range(M) if len(ley[j]) > 1], reverse=True)[:3]
        for w, j in alt:
            if w > .01: o.append(Modelo(b.F, [[(1., q[1 if i == j else 0][1])] for i, q in enumerate(ley)], bits - math.log2(w), o[0].filtra, memoria, o[0].duda))
        return o[:8]
    def recuerda(s, m, E, mem):
        "solo se llama si la ley paso la comprobacion"
        p = mem.setdefault('piezas', []); r = mem.setdefault('rec', {}); er = []
        for ls in m.leyes:
            w, l = ls[0]
            for h in _hojas(l): r[h.fam] = r.get(h.fam, 0.) + 1 / len(m.leyes)
            er.append(l.e)
            if w > .5:
                for t in _tablas((w, l)):
                    T = _densa(t, m.F)
                    if T is not None and T.size // T.shape[-1] >= 4 and Pieza(T).sabe > .4: _junta(T, p)
        z = sum(r.values())
        if z > 60: mem['rec'] = {k: v * 60 / z for k, v in r.items()}
        mem['e'] = float(np.clip(math.sqrt(mem.get('e', .03) * max(.003, np.median(er))), .01, .15)); p.sort(key=lambda q: -q.usos * q.sabe); del p[40:]
    def repara(s, m, E, forma, segundos):
        "la ley vieja entra como una ley mas, barata: se cambia la salida (o la accion, o la rama) que falla y lo demas se queda"
        return s.ajusta(E, forma, m.mem or {}, segundos, viejo=m)
def _hojas(l): h = l.hijos(); return [l] if not h else [l] * (l.tipo in 'cs') + [q for x in h for q in _hojas(x)]
def _tablas(wl): return [l for l in _hojas(wl[1]) if l.tipo == 't' and len(l.args) > 1 and l.fam != 'azar']
def _densa(l, F):
    T = np.zeros([F.card[i] for i in l.args] + [l.K])
    if T.size > 20000: return None
    for a, x in l.logs.items():
        if min(a) >= 0: T[a] = x - np.max(x)
    return T
LENGUAJES = [Enteros()]
def _calienta():
    "compila al cargar, para que el primer ajuste no pague la espera"
    r = np.random.default_rng(0); X = r.integers(0, 3, (3, 12)); y = r.integers(0, 3, 12); c = np.array([3, 3, 3]); C = np.array([[0, 1]]); _cuenta(X.astype(np.int8), y, 3); _evid(X, c, C, y[None], 3, -.1, -3.); _evidG(X, c, C, X[:1], y, 0, 3, -.1, -3.); _evidD(X, c, C, y, 3); _evidC(X, c, C, y, X[:2] > 0, 3, -.1, -3.); _sel(X, c, C, np.log(r.random((3, 12))))
_calienta()
_yo.__dict__.update({k: v for k, v in globals().items() if not k.startswith('__')})                                                    # para poder guardar la memoria con pickle
