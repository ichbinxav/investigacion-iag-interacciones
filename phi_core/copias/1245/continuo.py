"""Lenguaje 'continuo': ecuaciones en diferencias dispersas para salidas reales.
Un termino es un producto de factores f(suma de w*columna + c). Las columnas son lo visto (x), los mandos (u), sus retardos y memorias que se
apagan solas (lo que no se ve se recupera del pasado). De una biblioteca grande se eligen pocos terminos con un criterio de informacion (PHI-140, 146, 150);
si no basta, se inventan terminos y se afinan por dentro; si la medida tiene ruido, un filtro lo separa del estado; repara() cambia uno o dos numeros (PHI-152)."""
import math, time
import numpy as np
from scipy.special import stdtr
from scipy.optimize import minimize
from collections import namedtuple
COMITE = True; LAM = (.5, .8, .95, 1.); FAM = ('x', 'x1', 'x2', 'mem')     # familias: sin pasado, un retardo, dos retardos, memorias
F = dict(id=lambda s: s, p2=lambda s: s * s, p3=lambda s: s * s * s, sen=np.sin, cos=np.cos, tanh=np.tanh, abs=np.abs, exp=lambda s: np.exp(np.clip(s, -30, 30)), inv=lambda s: 1 / (1 + s * s), rac=lambda s: 1 / (np.abs(s) + 1e-9),
         gau=lambda s: np.exp(-s * s), rampa=lambda s: np.maximum(s, 0.), paso=lambda s: (s > 0) * 1., es=lambda s: (np.abs(s) < .5) * 1.)
F1 = dict(id=lambda s: s, p2=lambda s: s * s, p3=lambda s: s * s * s, sen=math.sin, cos=math.cos, tanh=math.tanh, abs=abs, exp=lambda s: math.exp(min(30., max(-30., s))), inv=lambda s: 1 / (1 + s * s), rac=lambda s: 1 / (abs(s) + 1e-9),
          gau=lambda s: math.exp(-min(700., s * s)), rampa=lambda s: max(s, 0.), paso=lambda s: float(s > 0), es=lambda s: float(abs(s) < .5))
SUAVE = ('sen', 'cos', 'tanh', 'exp', 'inv', 'gau', 'rampa', 'abs', 'rac')      # los que se afinan por dentro
def fac(f, *cols, w=1., c=0.): return (f, tuple((k, w if not isinstance(w, tuple) else w[i]) for i, k in enumerate(cols)), c)
def ev(t, Z):
    "valor de un termino en muchas filas; los numeros de dentro pueden ser vectores"
    r = 1.
    for f, v, c in t:
        s = c
        for k, w in v: s = s + w * Z[..., k]
        r = r * F[f](s)
    return r if t else np.ones(Z.shape[:-1])
def ev1(t, z):
    r = 1.
    for f, v, c in t:
        s = c
        for k, w in v: s += w * z[k]
        r *= F1[f](s)
    return r
class Plano:
    "donde esta cada columna: x con 3 retardos, u con 3 retardos, memorias"
    def __init__(p, forma):
        p.nx, p.nu = len(forma['salida']), len(forma['entrada']); p.ent = forma['entrada']; p.tipo = forma['salida']; p.hx = p.nx if p.nx <= 4 else 0; p.hu = p.nu if p.nu <= 6 else 0
        p.h0 = 3 * (p.nx + p.nu); p.nh = p.hu + p.hx + 1; p.n = p.h0 + len(LAM) * p.nh; p.disc = [k for k, (a, b, e) in enumerate(p.ent) if e and b - a <= 7]
        p.lag = [i // p.nx if i < 3 * p.nx else (i - 3 * p.nx) // max(1, p.nu) if i < p.h0 else 3 for i in range(p.n)]
    def x(p, j, l=0): return l * p.nx + j
    def u(p, k, l=0): return 3 * p.nx + l * p.nu + k
    def nom(p, i):
        if i < 3 * p.nx: return f'x{i % p.nx}' + "'" * (i // p.nx)
        if i < p.h0: i -= 3 * p.nx; return f'u{i % p.nu}' + "'" * (i // p.nu)
        i -= p.h0; l, i = divmod(i, p.nh); return f'mem{l}(' + (f'u{i}' if i < p.hu else f'x{i - p.hu}' if i < p.nh - 1 else 'inicio') + ')'
    def rol(p, i, j):
        "papel de una columna vista desde la salida j: sirve para llevar terminos de un universo a otro"
        if i < 3 * p.nx: return ('yo' if i % p.nx == j else 'otra', i // p.nx)
        if i < p.h0: return ('mando', (i - 3 * p.nx) // p.nu)
        l, i = divmod(i - p.h0, p.nh); return ('mem', l, 'mando' if i < p.hu else 'x' if i < p.nh - 1 else 'inicio')
def letra(p, t):
    if not t: return '1'
    o = []
    for f, v, c in t:
        s = ' + '.join((p.nom(k) if abs(w - 1) < 1e-9 else f'{w:.3g}*{p.nom(k)}') for k, w in v) + (f' + {c:.3g}' if c else '')
        o.append(s if f == 'id' else f'[{s} = 0]' if f == 'es' else f'({s})^{f[1]}' if f in ('p2', 'p3') else f'{f}({s})')
    return '*'.join(o)
class Datos:
    "episodios en una tabla: [episodio, paso, columna]"
    def __init__(d, E, p):
        E = [e for e in E if len(e) > 1]; d.p = p; d.ne = len(E); d.T = max(len(e) for e in E) - 1; d.O = np.zeros((d.ne, d.T + 1, p.nx)); d.U = np.zeros((d.ne, d.T, p.nu)); d.ok = np.zeros((d.ne, d.T), bool)
        for i, e in enumerate(E):
            d.O[i, :len(e)] = [o for _, o in e]; d.ok[i, :len(e) - 1] = True
            if p.nu: d.U[i, :len(e) - 1] = [u for u, _ in e[1:]]
        d.tt = np.broadcast_to(np.arange(d.T), d.ok.shape)[d.ok]; d.Y = d.O[:, 1:][d.ok]; d.esc = d.Y.std(0) + 1e-9 * (1 + np.abs(d.Y).max(0)) + 1e-12; d.med = d.Y.mean(0); d.lo = d.Y.min(0); d.hi = d.Y.max(0)
        d.pone(d.O)
    def pone(d, S):
        "columnas a partir del estado S (lo medido, o lo filtrado)"
        p = d.p; Z = np.zeros((d.ne, d.T, p.n)); h = np.zeros((d.ne, len(LAM), p.nh)); h[:, :, -1] = 1.; lam = np.array(LAM)[None, :, None]
        for t in range(d.T):
            for l in range(3): Z[:, t, l * p.nx:(l + 1) * p.nx] = S[:, max(0, t - l)]
            for l in range(min(3, t + 1)): Z[:, t, 3 * p.nx + l * p.nu:3 * p.nx + (l + 1) * p.nu] = d.U[:, t - l]
            Z[:, t, p.h0:] = h.reshape(d.ne, -1); h = lam * h; h[:, :, :p.hu] += d.U[:, t, None, :p.hu]; h[:, :, p.hu:p.hu + p.hx] += S[:, t, None, :p.hx]
        d.Z = Z[d.ok]; d.col = {}
    def c(d, t):
        if t not in d.col: d.col[t] = ev(t, d.Z)
        return d.col[t]
# ---------- biblioteca
def biblio(p, fam):
    "terminos por clases, de lo mas simple a lo mas raro. Devuelve [(termino, clase)]"
    a = [p.x(j) for j in range(p.nx)] + [p.u(k) for k in range(p.nu)]; L = [((), 0)]; d = len(a)
    b = [] if fam == 'x' else [i for i in range(p.h0) if 0 < p.lag[i] <= (1 if fam == 'x1' else 2)] if fam != 'mem' else [i for i in range(p.h0, p.n)]
    L += [((fac('id', i),), 1) for i in a + b]; L += [((fac('id', i), fac('id', k)) if i != k else (fac('p2', i),), 2) for n, i in enumerate(a) for k in a[n:]]
    if d <= 7: L += [((fac('id', i), fac('id', k)), 3) for i in a for k in b if p.lag[k] in (1, 3)]
    if d <= 7 and fam in ('x1', 'x2'):
        e = [k for k in b if p.lag[k] == 1]; L += [((fac('p2', k),), 3) for k in e]
        if d <= 5: L += [((fac('id', i), fac('id', k)), 3) for n, i in enumerate(e) for k in e[n + 1:]] + [((fac(f, k),), 4) for k in e for f in ('p3', 'sen', 'cos', 'abs', 'tanh')]
    L += [((fac(f, i),), 3) for i in a for f in ('p3', 'sen', 'cos', 'abs', 'tanh')]
    if d <= 5: L += [((fac('p2', i), fac('id', k)), 4) for i in a for k in a if i != k] + [((fac('id', i), fac('id', k), fac('id', m)), 4) for n, i in enumerate(a) for q, k in enumerate(a[n + 1:], n + 1) for m in a[q + 1:]]
    if d <= 7: L += [((fac('sen', i), fac('id', k)), 4) for i in a for k in a if i != k]
    if p.nx <= 8: L += [((fac('sen', p.x(i), p.x(k), w=(1., -1.)),), 4) for i in range(p.nx) for k in range(i + 1, p.nx)]
    for k in p.disc:
        m, M, _ = p.ent[k]; v = range(m, M + 1) if M - m > 1 else ()          # con dos valores basta u
        I = [fac('es', p.u(k), c=-float(z)) for z in v]; L += [((q,), 2) for q in I]
        if d <= 9: L += [((q, fac('id', i)), 3) for q in I for i in a + (b if fam in ('x1', 'x2') and d <= 5 else []) if i != p.u(k)]
    return L

def precios(L, n, dentro=None):
    "coste de cada termino: un numero mas y haberlo buscado entre los de su clase"
    k = np.array([c for _, c in L]); N = np.bincount(k, minlength=8); return math.log(n) + np.where(k == 0, 0., 2 * np.log(np.maximum(1, N[k]) * 1.) + .5 * k) + (0. if dentro is None else dentro * math.log(n))
# ---------- seleccion dispersa
def ic(rss, n, k, coste, piso, s2=None): return (rss / s2 if s2 else n * np.log(np.maximum(rss, piso) / max(1, n - k))) + coste
def elige(D, y, cos, kmax, piso, s2=None, vueltas=3):
    "hacia delante, y luego cambiar o quitar uno a uno. Devuelve (ic, soporte, segundo mejor)"
    n = len(y); nor = np.sqrt((D * D).sum(0)); nor[(nor < 1e-12) | ~np.isfinite(nor)] = np.inf; D = D / nor; viv = np.isfinite(nor); yy = float(y @ y); mej = (ic(yy, n, 0, 0., piso, s2), [], None); S = []; r = y.copy(); d = viv * 1.; cS = 0.; ult = 0; Q = []
    def gana(d, c, rss, k, cS):
        nr = np.maximum(rss - np.where(d > 1e-7, c * c / np.maximum(d, 1e-12), 0.), 0.); v = ic(nr, n, k, cS + cos, piso, s2); v[d <= 1e-7] = np.inf; return v
    c = y @ D
    for k in range(1, kmax + 1):
        v = gana(d, c, float(r @ r), k, cS); j = int(v.argmin())
        if not np.isfinite(v[j]): break
        q = D[:, j].copy()
        for _ in range(2):
            for z in Q: q -= z * (z @ q)
        q /= np.linalg.norm(q); Q.append(q); S.append(j); a = q @ D; r = r - q * (q @ r); c = r @ D; d = d - a * a; cS += cos[j]
        if v[j] < mej[0]: mej = (float(v[j]), list(S), None); ult = k
        if k - ult >= 3 or r @ r <= piso: break
    b, S, seg = mej
    for _ in range(vueltas):
        cambio = False
        for i in list(S):
            R = [s for s in S if s != i]; cS = float(cos[R].sum()); Q = np.linalg.qr(D[:, R])[0] if R else np.zeros((n, 0)); r = y - Q @ (Q.T @ y); r = r - Q @ (Q.T @ r); A = Q.T @ D; d = viv - (A * A).sum(0); rss = float(r @ r); v = gana(d, r @ D, rss, len(S), cS); v[R] = np.inf; f = ic(rss, n, len(R), cS, piso, s2)
            if f < b - 1e-9: b, S, cambio = float(f), R, True; continue
            j = int(v.argmin())
            if v[j] < b - 1e-6: seg = (b, list(S)); b, S, cambio = float(v[j]), R + [j], True; continue
            v[i] = np.inf; j = int(v.argmin())
            if np.isfinite(v[j]) and (seg is None or v[j] < seg[0]) and set(R + [j]) != set(S): seg = (float(v[j]), R + [j])
        # anadir otro despues de los cambios
        if len(S) < kmax:
            Q = np.linalg.qr(D[:, S])[0] if S else np.zeros((n, 0)); r = y - Q @ (Q.T @ y); A = Q.T @ D; v = gana(viv - (A * A).sum(0), r @ D, float(r @ r), len(S) + 1, float(cos[S].sum())); j = int(v.argmin())
            if v[j] < b - 1e-6: b, S, cambio = float(v[j]), S + [j], True
        if not cambio: break
    return b, S, seg
def cuad(D, y):
    e = np.sqrt((D * D).sum(0)) + 1e-300; A = D / e; w = np.linalg.lstsq(A, y, rcond=1e-10)[0]; w = w + np.linalg.lstsq(A, y - A @ w, rcond=1e-10)[0]; C = np.linalg.pinv(A.T @ A, rcond=1e-12) / np.outer(e, e); return w / e, C
# ---------- numeros de dentro de los terminos
def huecos(T): return [(i, a, b) for i, t in enumerate(T) for a, (f, v, c) in enumerate(t) if f in SUAVE for b in list(range(len(v))) + ([-1] if c else [])]
def lee(T, H): return [T[i][a][2] if b < 0 else T[i][a][1][b][1] for i, a, b in H]
def pon(T, H, q):
    T = [[[f, [list(x) for x in v], c] for f, v, c in t] for t in T]
    for (i, a, b), z in zip(H, q):
        if b < 0: T[i][a][2] = z
        else: T[i][a][1][b][1] = z
    return [tuple((f, tuple(tuple(x) for x in v), c) for f, v, c in t) for t in T]
def lm(res, q, it=8, tol=1e-7):
    "Levenberg-Marquardt con derivadas numericas hechas en bloque: res(matriz de parametros) -> matriz de restos"
    q = np.array(q, float); r = res(q[None])[0]; f = float(r @ r); mu = 1e-3; m = len(q)
    for _ in range(it):
        h = 1e-6 * (np.abs(q) + .01); J = ((res(q[None] + np.diag(h)) - r) / h[:, None]).T; g = J.T @ r; A = J.T @ J; bien = False
        for _ in range(5):
            try: s = -np.linalg.solve(A + mu * np.diag(np.diag(A) + 1e-12), g)
            except np.linalg.LinAlgError: mu *= 10; continue
            r2 = res((q + s)[None])[0]; f2 = float(r2 @ r2)
            if f2 < f: bien = True; break
            mu *= 8
        if not bien: break
        q = q + s; mu = max(1e-9, mu / 10); fin = f - f2 < tol * f; r, f = r2, f2
        if fin: break
    return q, f
def afina(T, w, Z, y, it=8):
    "mueve a la vez los pesos y lo de dentro (frecuencias, umbrales, saturaciones)"
    H = huecos(T)
    if not H: return T, w, None
    k = len(T); e = np.array([np.sqrt(np.mean(ev(t, Z) ** 2)) + 1e-12 for t in T])
    def res(P): U = pon(T, H, [P[:, k + i, None] for i in range(len(H))]); return sum(P[:, i, None] / e[i] * ev(t, Z[None]) for i, t in enumerate(U)) - y
    q, f = lm(res, list(w * e) + lee(T, H), it); return pon(T, H, [float(v) for v in q[k:]]), q[:k] / e, f
# ---------- una ley para una salida
class Ley:
    __slots__ = ('T', 'w', 'C', 's2', 'nu', 'coste', 'ic', 'st')
    def __init__(l, T, w, C, s2, nu, coste=0., ic=0.): l.T, l.w, l.C, l.s2, l.nu, l.coste, l.ic, l.st = T, np.asarray(w, float), C, s2, nu, coste, ic, None
    def copia(l): q = Ley(list(l.T), l.w.copy(), l.C, l.s2, l.nu, l.coste, l.ic); q.st = l.st; return q
def hazley(T, Z, y, coste, piso):
    D = np.stack([ev(t, Z) for t in T], 1) if T else np.zeros((len(y), 0)); w, C = cuad(D, y) if T else (np.zeros(0), np.zeros((0, 0))); r = y - D @ w; n = len(y); k = len(T) + len(huecos([t for t in T if raro(t)])); g = max(1., n - 1.5 * k); rss = float(r @ r); return Ley(T, w, C, max(rss, piso) / g, max(2., g), coste, float(ic(rss, n, k, coste, piso)))
def afilado(t, e): return any(f in SUAVE and abs(w) * e[k] > 8 for f, v, _ in t for k, w in v)      # una funcion tan estrecha solo memoriza puntos
def raro(t): return any(f in SUAVE + ('paso',) and (c != 0 or any(abs(w) != 1 for _, w in v) or f == 'paso') for f, v, c in t)
def restos(l, Z, y): return y - (np.stack([ev(t, Z) for t in l.T], 1) @ l.w if l.T else 0.)
def escoge(d, L, cos, j, I, kmax, piso, extra=()):
    "seleccion para la salida j con las filas I"
    TT = [t for t, _ in L]; D = np.stack([d.c(t) for t in TT], 1)[I]; D = np.where(np.isfinite(D) & (np.abs(D) < 1e12), D, 0.); y = d.Y[I, j]; b, S, seg = elige(D, y, cos, kmax, piso); return b, [TT[s] for s in S], float(cos[S].sum()), None if seg is None or not seg[1] else ([TT[s] for s in seg[1]], float(cos[seg[1]].sum())), D
def inventa(d, p, fam, T, j, I, r, usa):
    "terminos nuevos: funciones con numeros por dentro, umbrales, y combinaciones de los terminos que ya se usan"
    a = [p.x(i) for i in range(p.nx)] + [p.u(k) for k in range(p.nu)]; Z = d.Z[I]; o = []; vs = a + [i for i in usa if i not in a]; vs = [i for i in vs if len(np.unique(Z[:40, i])) > 4][:12]; ps = [(i,) for i in vs]
    if len(vs) <= 7: ps += [(i, k) for n, i in enumerate(vs) for k in vs[n + 1:]]
    for v in ps:
        for sg in ((1.,), (1., -1.))[len(v) - 1]:
            s = Z[:, v[0]] + (sg * Z[:, v[1]] if len(v) > 1 else 0.); e = s.std() + 1e-9; W = lambda w: w if len(v) == 1 else (w, sg * w)
            for g in (.4, .8, 1.3, 2., 2.9, 4., 5.5): o += [(fac(f, *v, w=W(g / e)),) for f in (('sen', 'cos', 'tanh', 'inv', 'exp') if len(v) == 1 else ('sen', 'cos', 'tanh'))]
            if len(v) == 1:
                o += [(fac('exp', *v, w=-g / e),) for g in (.4, 1., 2.)]
                for c in np.quantile(s, (.1, .2, .3, .4, .5, .6, .7, .8, .9)):
                    c = float(c); q = fac('paso', *v, c=-c); o += [(q,), (fac('rampa', *v, c=-c),), (fac('tanh', *v, w=2 / e, c=-2 * c / e),), (fac('gau', *v, w=1.5 / e, c=-1.5 * c / e),)]
                    if len(vs) <= 5: o += [(q, fac('id', i)) for i in vs]
                if s.min() > 0: o += [(fac('rac', *v, c=float(c)),) for c in (0., .5 * e, 2 * e)]
                if len(vs) <= 5: o += [(fac(f, *v, w=g / e), fac('id', i)) for g in (.8, 2.) for f in ('sen', 'cos', 'tanh', 'inv', 'exp') for i in a] + ([(fac('rac', *v, c=float(c)), fac('id', i)) for c in (.3 * e, e, 3 * e) for i in a] if s.min() >= 0 else [])
    U = [t for t in T if t]; o += [t + (fac('id', i),) for t in U for i in a if len(t) < 3] + [t + u for n, t in enumerate(U) for u in U[n:] if len(t + u) <= 3]   # combinar lo que ya usa
    lin = [(t[0][1][0][0], w) for t, w in zip(T, usa.get('w', ())) if len(t) == 1 and t[0][0] == 'id']
    if lin and len(lin) <= 6: o += [((f, tuple((k, float(w * g)) for k, w in lin), 0.),) for f in ('tanh', 'sen', 'inv', 'rampa', 'abs') for g in ((.5, 1., 2.) if f in ('tanh', 'sen', 'inv') else (1.,))] + [((f, tuple((k, float(-w)) for k, w in lin), 0.),) for f in ('rampa',)]
    return list(dict.fromkeys(o))
class Usa(dict):
    def __iter__(s): return iter([k for k in dict.keys(s) if k != 'w'])
def busca(d, p, fam, j, I, mem, piso, fin, crea=True):
    "la mejor ley de una familia para la salida j. Devuelve [Ley]"
    n = int(I.sum()); kmax = max(1, min(14, (n - 2) // 3)); L = d.lib.setdefault(fam, biblio(p, fam)); L, ab = recuerdos(p, L, mem, j, fam); cos = precios(L, n); cos = np.minimum(cos, math.log(n) + ab)
    b, T, co, seg, D = escoge(d, L, cos, j, I, kmax, piso); Z = d.Z[I]; y = d.Y[I, j]; o = [hazley(T, Z, y, co, piso)]
    if seg: o.append(hazley(seg[0], Z, y, seg[1], piso))
    if not crea or n < 20: return o
    pool = []; cp = []; mejor = o[0]; l1 = [i for i, (t, c) in enumerate(L) if c <= 1]
    _, S, _ = elige(D[:, l1], y, cos[l1], min(kmax, 8), piso); arr = [[L[l1[s]][0] for s in S]]
    for vuelta in range(3):
        if time.process_time() > fin or mejor.s2 <= 4 * piso / n: break
        viejo = mejor.ic
        for T0 in ([mejor.T] + arr if vuelta == 0 else [mejor.T]):
            w0, _ = cuad(np.stack([ev(t, Z) for t in T0], 1), y) if T0 else (np.zeros(0), 0); u = Usa((c[0], 1) for t in T0 for _, v, _ in t for c in v); u['w'] = w0; N = inventa(d, p, fam, T0, j, I, None, u); G = np.stack([ev(t, Z) for t in N], 1); G = np.where(np.isfinite(G) & (np.abs(G) < 1e12), G, 0.)
            Q = np.linalg.qr(np.stack([ev(t, Z) for t in T0] or [np.ones(n)], 1))[0]; r = y - Q @ (Q.T @ y); A = Q.T @ G; nn = (G * G).sum(0) + 1e-300; q = nn - (A * A).sum(0); v = np.where(q > 1e-6 * nn, (r @ G) ** 2 / np.maximum(q, 1e-300), 0.); vis = []; formas = {}; e = Z.std(0) + 1e-9
            for x in N: g = tuple((f, tuple(k for k, _ in vv)) for f, vv, _ in x); formas.setdefault((len(g), max(len(z[1]) for z in g)), set()).add(g)
            for i in np.argsort(-v)[:60]:
                fa = tuple((f, tuple(k for k, _ in vv)) for f, vv, _ in N[i])
                if fa in vis: continue
                vis.append(fa); pr = math.log(n) + 2 * math.log(len(formas[len(fa), max(len(z[1]) for z in fa)]) * len(formas)) + 2.
                if len(vis) > 4 or time.process_time() > fin: break
                T1 = T0 + [N[i]]; w1, _ = cuad(np.stack([ev(t, Z) for t in T1], 1), y); H = len(huecos([N[i]])); nuevo = [N[i]]
                if H and n > len(T1) + H + 4:
                    nuevo.append(afina(T1, w1, Z, y)[0][-1])
                    if all(c == 0 for _, _, c in N[i]): fase = tuple((f, vv, .05 if f in SUAVE else c) for f, vv, c in nuevo[-1]); nuevo.append(afina(T0 + [fase], w1, Z, y)[0][-1])     # con desfase
                for t in nuevo:
                    if t not in pool and np.isfinite(ev(t, Z)).all() and not afilado(t, e): pool.append(t); cp.append(pr + len(huecos([t])) * math.log(n))
        if not pool: break
        L2 = L + [(t, 5) for t in pool]; c2 = np.r_[cos, cp]; b, T, co, seg, D = escoge(d, L2, c2, j, I, kmax, piso); l = hazley(T, Z, y, co, piso); H = huecos([t for t in T if raro(t)])
        if H and n > len(T) + len(H) + 4:
            R = [i for i, t in enumerate(T) if raro(t)]; q, _, _ = afina([T[i] for i in R], l.w[R], Z, y - np.stack([ev(T[i], Z) for i in range(len(T)) if i not in R] + [np.zeros(n)], 1) @ np.r_[l.w[[i for i in range(len(T)) if i not in R]], 0.], 5); T2 = list(T)
            for i, t in zip(R, q): T2[i] = t
            l2 = hazley(T2, Z, y, co, piso)
            if l2.ic < l.ic and not any(afilado(T2[i], e) for i in R):
                for i in R:
                    if T2[i] not in pool: pool.append(T2[i]); cp.append(pr + len(huecos([T2[i]])) * math.log(n))
                l = l2
        if l.ic < mejor.ic: o.insert(0, l); mejor = l
        if mejor.ic > viejo - 2: break
    return sorted(o, key=lambda l: l.ic)[:3]
# ---------- memoria: plantillas de terminos por papeles
def plantilla(p, t, j): return tuple((f, tuple((p.rol(k, j), round(w, 2) if f in SUAVE else 1.) for k, w in v), round(c, 2)) for f, v, c in t)
def recuerdos(p, L, mem, j, fam):
    "termino ya comprobado en otros universos: mas barato; y los inventados entran en la biblioteca"
    M = mem.get('plantillas') if mem else None
    if not M: return L, np.full(len(L), np.inf)
    tot = sum(M.values()); L = list(L); hay = {t for t, _ in L}; dq = {'x': 0, 'x1': 1, 'x2': 2, 'mem': 0}[fam]; rol = {}
    for i in range(p.n):
        if p.lag[i] <= dq or p.lag[i] == 3 and fam == 'mem': rol.setdefault(p.rol(i, j), []).append(i)
    for q in sorted(M, key=M.get, reverse=True)[:40]:
        if not any(f in SUAVE + ('paso',) for f, _, _ in q) and len(q) < 3: continue
        W = [()]
        for f, v, c in q:
            Vs = [()]
            for r, w in v: Vs = [a + ((i, w),) for a in Vs for i in rol.get(r, []) if i not in [z[0] for z in a]][:40]
            W = [a + ((f, b, c),) for a in W for b in Vs][:60]
        for t in W:
            if t and t not in hay: hay.add(t); L.append((t, 5))
    pl = [plantilla(p, t, j) for t, _ in L]; N = {}
    for q in pl: N[q] = N.get(q, 0) + 1
    return L, np.array([2 * math.log(2 * (tot + 2) / M[q] * N[q]) if q in M else np.inf for q in pl])
# ---------- modelo
Est = namedtuple('Est', 't X U h')      # paso, x (con pasado), u (pasado), memorias
class Modelo:
    def __init__(m, p, d, leyes, fam, lam=LAM, K=None):
        m.p, m.leyes, m.fam, m.lam, m.K = p, leyes, fam, tuple(lam), K; m.med, m.esc, m.lo, m.hi = d.med, d.esc, d.lo, d.hi; m.cota = d.cota; m.raros = np.full(p.nx, .01); m.cam = ''; m._c = None
    @property
    def bits(m): return float(sum(l.coste for q in m.leyes for l in set(q)) / 1.386 + (0 if m.K is None else 6 * m.p.nx))
    def precio(m): return float(sum(l.coste for q in m.leyes for l in set(q)) + (0 if m.K is None else 8 * m.p.nx))
    def ley(m, j, t): q = m.leyes[j]; return q[min(t, len(q) - 1)]
    def inicia(m, o): h = [0.] * (len(m.lam) * m.p.nh); h[m.p.nh - 1::m.p.nh] = [1.] * len(m.lam); x = tuple(map(float, o)); return Est(0, (x, x, x), ((0.,) * m.p.nu,) * 2, tuple(h))
    def _cal(m, e, u):
        if m._c is not None and m._c[0] is e and m._c[1] == u: return m._c[2]
        z = [v for x in e.X for v in x] + [float(v) for v in u] + [v for x in e.U for v in x] + list(e.h); R = []
        for j in range(m.p.nx):
            l = m.ley(j, e.t); f = np.array([ev1(t, z) for t in l.T]); a = float(f @ l.w) if len(f) else 0.; A = m.hi[j] - m.lo[j] + 1e-9; b = min(m.hi[j] + 2 * A, max(m.lo[j] - 2 * A, a)) if a == a else m.med[j]
            b = min(m.cota[1][j], max(m.cota[0][j], b)); s2 = l.s2 if l.st is None else l.st[min(e.t, len(l.st) - 1)]; R.append((b, math.sqrt(s2 * (1 + min(1e6, max(0., float(f @ l.C @ f)))) + ((a - b) ** 2 if abs(a) < 1e9 and not (m.cota[0][j] >= b or m.cota[1][j] <= b) else 0.)), l.nu))
        m._c = (e, u, R); return R
    def predice(m, e, u): return tuple(int(min(m.hi[j], max(m.lo[j], round(r[0])))) if m.p.tipo[j] == 'entero' else r[0] for j, r in enumerate(m._cal(e, u)))
    def logp(m, e, u, o):
        s = 0.
        for j, ((a, b, nu), x) in enumerate(zip(m._cal(e, u), o)):
            q = m.raros[j]
            if m.p.tipo[j] == 'entero': d = float(stdtr(nu, (x + .5 - a) / b) - stdtr(nu, (x - .5 - a) / b)); f = 1 / (m.hi[j] - m.lo[j] + 3)
            else: d = math.exp(math.lgamma(nu / 2 + .5) - math.lgamma(nu / 2) - .5 * math.log(nu * math.pi) - math.log(b) - (nu + 1) / 2 * math.log1p(((x - a) / b) ** 2 / nu)); c = 2 * m.esc[j]; f = math.exp(-.5 * min(1400., ((x - m.med[j]) / c) ** 2)) / (2.5066 * c)
            s += math.log(max(1e-300, (1 - q) * d + q * f))
        return max(-30., s)
    def avanza(m, e, u, o):
        p = m.p; x = tuple(map(float, o))
        if m.K is not None: R = m._cal(e, u); x = tuple(r[0] + (k + (1 - k) / (e.t + 2)) * (v - r[0]) for r, k, v in zip(R, m.K, x))
        g = [float(v) for v in u]; ent = g[:p.hu] + list(e.X[0][:p.hx]) + [0.]; h = tuple(m.lam[i // p.nh] * v + ent[i % p.nh] for i, v in enumerate(e.h)); return Est(e.t + 1, (x,) + e.X[:2], (tuple(g), e.U[0]), h)
    def red(m): return {j: sorted({k % m.p.nx for t in m.leyes[j][-1].T for _, v, _ in t for k, _ in v if k < 3 * m.p.nx}) for j in range(m.p.nx)}
    def texto(m):
        o = []
        for j in range(m.p.nx): l = m.leyes[j][-1]; o.append(f'x{j}+ = ' + (' '.join(f'{w:+.4g}*{letra(m.p, t)}' for t, w in zip(l.T, l.w)) or '0') + f' (ruido {math.sqrt(l.s2):.2g})')
        if m.fam == 'mem' or any(k >= m.p.h0 for q in m.leyes for t in q[-1].T for _, v, _ in t for k, _ in v): o.append('mem se apagan con ' + ', '.join(f'{v:.3g}' for v in m.lam))
        if m.K is not None: o.append('medida con ruido, filtro ' + ', '.join(f'{k:.2f}' for k in m.K))
        return m.cam + '; '.join(o)
def corre(m, d, leyes=None, lam=None, K=None, tau=0):
    "restos de un paso en todos los episodios a la vez; con filtro el estado es una mezcla de lo previsto y lo medido. Los numeros pueden ser matrices [P,1]"
    p = d.p; leyes = leyes or [[(l.T, l.w) for l in q] for q in m.leyes]; lam = m.lam if lam is None else lam; K = m.K if K is None else K; P = 1
    for q in leyes:
        for T, w in q:
            for v in w: P = max(P, np.size(v))
    for v in lam: P = max(P, np.size(v))
    X = [np.broadcast_to(d.O[None, :, 0], (P, d.ne, p.nx))] * 3; U0 = np.zeros((d.ne, p.nu)); U = [U0, U0]; h = np.zeros((P, d.ne, len(lam), p.nh)); h[..., -1] = 1.; R = np.zeros((P, d.ne, d.T, p.nx)); S = [X[0]]; L = np.stack([np.broadcast_to(np.asarray(v, float).reshape(-1, 1), (P, 1)) for v in lam], -1)[..., None]
    for t in range(d.T):
        ut = d.U[:, t]; Z = np.concatenate(X + [np.broadcast_to(v, (P,) + v.shape) for v in [ut] + U] + [h.reshape(P, d.ne, -1)], -1); x = np.empty((P, d.ne, p.nx))
        for j in range(p.nx):
            T, w = leyes[j][min(t, len(leyes[j]) - 1)]; a = np.zeros((P, d.ne))
            for q, v in zip(T, w): a = a + v * ev(q, Z)
            if t < tau: l = m.ley(j, t); a[:, 0] = sum((v * ev(q, Z[:, 0]) for q, v in zip(l.T, l.w)), np.zeros(P))      # antes del cambio manda la ley vieja
            a = np.nan_to_num(a, nan=1e6, posinf=1e6, neginf=-1e6); A = d.hi[j] - d.lo[j]; a = np.clip(a, max(d.cota[0][j], d.lo[j] - 2 * A), min(d.cota[1][j], d.hi[j] + 2 * A)); r = d.O[None, :, t + 1, j] - a; R[:, :, t, j] = r; x[..., j] = d.O[None, :, t + 1, j] if K is None else a + (K[j] + (1 - K[j]) / (t + 2)) * r
        h = L * h; h[..., :p.hu] += ut[None, :, None, :p.hu]; h[..., p.hu:p.hu + p.hx] += X[0][:, :, None, :p.hx]; X = [x] + X[:2]; U = [ut, U[0]]; S.append(x)
    return R, np.stack(S, 2)
def ajuste_fino(m, d, K0, fin, it=6):
    "ajusta a la vez pesos, numeros de dentro, olvido de las memorias y filtro, sobre todos los episodios"
    p = d.p; pr = [q[-1] for q in m.leyes]; Hs = [huecos([t if raro(t) else () for t in l.T]) for l in pr]; usa = sorted({(k - p.h0) // p.nh for l in pr for t in l.T for _, v, _ in t for k, _ in v if k >= p.h0}); con = K0 is not None
    esc = [np.array([np.sqrt(np.mean(ev(t, d.Z) ** 2)) + 1e-9 for t in l.T]) for l in pr]; q0 = []
    for l, H, e in zip(pr, Hs, esc): q0 += list(l.w * e) + lee(l.T, H)
    a = len(q0); q0 += [m.lam[i] for i in usa]; b = len(q0); q0 += [math.log(k / (1 - k)) for k in K0] if con else []
    if len(q0) > 120 or len(q0) > .5 * d.ok.sum() * p.nx: return None
    sg = np.array([math.sqrt(l.s2) for l in pr])
    def abre(P):
        c = lambda i: P[:, i, None]; i = 0; o = []
        for l, H, e, q in zip(pr, Hs, esc, m.leyes): k = len(l.T); T = pon(l.T, H, [c(i + k + r) for r in range(len(H))]) if H else l.T; w = [c(i + r) / e[r] for r in range(k)]; i += k + len(H); o.append([(T, w) if z is l else (z.T, z.w) for z in q])
        lam = list(m.lam)
        for r, z in enumerate(usa): lam[z] = np.clip(c(a + r), 0., 1.02)
        return o, lam, [1 / (1 + np.exp(-np.clip(c(b + r), -8, 8))) for r in range(p.nx)] if con else None
    def res(P):
        o, lam, K = abre(P); R, _ = corre(m, d, o, lam, K); return (R[:, d.ok] / sg).reshape(len(P), -1)
    if not q0: return None
    q, f = lm(res, q0, it); o, lam, K = abre(q[None]); uno = lambda v: float(np.asarray(v).reshape(-1)[0]); n = Modelo(p, d, [[z.copia() for z in q_] for q_ in m.leyes], m.fam, [uno(v) for v in lam], None if not con else [uno(k) for k in K])
    for j in range(p.nx):
        T, w = o[j][-1]; l = Ley([tuple((g, tuple((k, uno(v)) for k, v in vv), uno(c)) for g, vv, c in t) for t in T], [uno(v) for v in w], pr[j].C, pr[j].s2, pr[j].nu, pr[j].coste); n.leyes[j] = [l if z is pr[j] else z.copia() for z in m.leyes[j]]
        if any(afilado(t, d.Z.std(0) + 1e-9) for t in l.T if raro(t)): return None
    return n
def calibra(m, d, piso):
    "ruido de verdad de cada paso, con lo que cuesta haber elegido; y la fraccion de datos raros"
    R, S = corre(m, d); R = R[0][d.ok]; pj = np.zeros(d.p.nx)
    for j in range(d.p.nx):
        q = m.leyes[j]; M = q[-1]; r = R[:, j]; k = len(M.T) + len(huecos([t for t in M.T if raro(t)])) + (m.K is not None); I = d.tt >= len(q) - 1; n = int(I.sum()); sm = 1.4826 * np.median(np.abs(r[I])) + math.sqrt(piso[j] / len(r)) if n else 1.
        g = max(1., n - 1.5 * k); R2 = r * r; raras = np.abs(r) > 7 * sm; rob = m.fam.endswith('robusta') and raras.mean() < .15; R2 = np.where(raras, 0., R2) if rob else R2; M.s2 = max(float(R2[I].sum()), piso[j]) / g; M.nu = max(2., g); m.raros[j] = min(.2, max(.01, (raras.sum() + .5) / len(r))) if rob else .01; st = []
        for t in range(4):
            if t < len(q) - 1: st.append(q[t].s2); continue
            a = d.tt == t if t < 3 else d.tt >= 3; st.append((float(R2[a].sum()) * n / g + 8 * M.s2) / (a.sum() + 8))
        M.st = st
        for t in range(len(q) - 1):
            a = d.tt == t; na = int(a.sum())
            if na and (m.K is not None or q[t] is M): q[t].s2 = max(q[t].s2, float(R2[a].sum()) / na) if q[t] is not M else q[t].s2
        s = np.array([(q[min(t, len(q) - 1)].s2) for t in range(len(q))]); pj[j] = sum(int((d.tt == t).sum() if t < len(q) - 1 else (d.tt >= t).sum()) * math.log(s[t]) for t in range(len(q))) + sum(l.coste for l in set(q))
    m.pj = pj + (0 if m.K is None else math.log(len(R))); m.punt = float(m.pj.sum()); return S[0]
class Comite(Modelo):
    "varias leyes que aun podrian ser verdad: promedia, y donde no estan de acuerdo lo dice con mas incertidumbre"
    def __init__(m, ms, W): b = ms[0]; Modelo.__init__(m, b.p, b, b.leyes, b.fam, b.lam, b.K); m.ms, m.W = ms, W; m.raros = sum(w * x.raros for w, x in zip(W, ms))
    @property
    def bits(m): return float(sum(w.mean() * x.bits for w, x in zip(m.W, m.ms)))
    def inicia(m, o): return tuple(x.inicia(o) for x in m.ms)
    def avanza(m, e, u, o): return tuple(x.avanza(z, u, o) for x, z in zip(m.ms, e))
    def _cal(m, e, u):
        if m._c is not None and m._c[0] is e and m._c[1] == u: return m._c[2]
        C = [x._cal(z, u) for x, z in zip(m.ms, e)]; R = []
        for j in range(m.p.nx): w = m.W[:, j]; a = sum(v * c[j][0] for v, c in zip(w, C)); R.append((a, math.sqrt(sum(v * (c[j][1] ** 2 + (c[j][0] - a) ** 2) for v, c in zip(w, C))), sum(v * c[j][2] for v, c in zip(w, C))))
        m._c = (e, u, R); return R
    def texto(m): return m.ms[0].texto() + f' | con {len(m.ms) - 1} leyes mas en duda'
def suave(X, y, it=22):
    "proceso gaussiano con una escala por columna; numeros por verosimilitud marginal. Devuelve (numeros, inversa, alfa, -log verosimilitud)"
    n, k = X.shape; S = X * X
    def cuenta(h):
        l = np.exp(-2 * h[:k]); a, b, s = np.exp(h[k:]); XL = X * l; q = S @ l; E = a * np.exp(-.5 * np.maximum(q[:, None] + q[None] - 2 * XL @ X.T, 0)); P = b * (X @ X.T + 1); L = np.linalg.cholesky(E + P + (s + 1e-9) * np.eye(n)); Li = np.linalg.solve(L, np.eye(n)); Ki = Li.T @ Li; return l, E, P, s, Ki, Ki @ y, float(np.log(np.diag(L)).sum())
    def f(h):
        try: l, E, P, s, Ki, al, dt = cuenta(h)
        except np.linalg.LinAlgError: return 1e9, np.zeros(k + 3)
        W = Ki - np.outer(al, al); V = W * E; g = l * (V.sum(1) @ S - ((V @ X) * X).sum(0)); ex = h - m0; return .5 * float(y @ al) + dt + .9189 * n + .05 * float(ex @ ex), np.r_[g, .5 * V.sum(), .5 * (W * P).sum(), .5 * s * np.trace(W)] + .1 * ex
    m0 = np.r_[np.full(k, 1.), 0., 0., -4.]; r = minimize(f, m0, jac=True, method='L-BFGS-B', bounds=[(-1.5, 6)] * k + [(-9, 6), (-9, 4), (-16, 1)], options=dict(maxiter=it)); h = r.x; c = cuenta(h); return h, c[4], c[5], .5 * float(y @ c[5]) + c[6] + .9189 * n
class Parecido(Modelo):
    "cuando ninguna ecuacion basta: situaciones parecidas dan resultados parecidos, y lejos de lo visto dice que no sabe"
    def __init__(m, p, d, b, fin):
        Modelo.__init__(m, p, d, b.leyes, 'parecido'); m.G = []; m.pj = np.full(p.nx, 1e9); m.raros = b.raros.copy(); lag = max([p.lag[k] for q in b.leyes for t in q[-1].T for _, v, _ in t for k, _ in v] or [0]); C = [i for l in range(3 if lag > 1 else lag + 1) for i in [p.x(j, l) for j in range(p.nx)] + [p.u(k, l) for k in range(p.nu)]]
        C = np.array([i for i in C if d.Z[:, i].std() > 1e-9][:16]); n = len(d.Y); I = np.arange(n) if n <= 220 else np.random.default_rng(0).choice(n, 220, replace=False); X = d.Z[I][:, C]; m.C, m.mx, m.sx = C, X.mean(0), X.std(0) + 1e-9; m.X = (X - m.mx) / m.sx; ult = 0.
        for j in range(p.nx):
            t = time.process_time(); y = d.Y[I, j]; a, e = y.mean(), y.std() + 1e-12
            if t + ult > fin or p.tipo[j] == 'entero' or e < 1e-9: m.G.append(None); continue
            h, Ki, al, nl = suave(m.X, (y - a) / e); m.G.append((np.exp(-2 * h[:-3]), *np.exp(h[-3:]), Ki, al, a, e)); m.pj[j] = (2 * nl + 2 * len(y) * math.log(e) - len(y) * 2.8379) * n / len(y) + len(h) * math.log(n); ult = time.process_time() - t
        m.punt = float(m.pj.sum())
    @property
    def bits(m): return 12. * len(m.C) * m.p.nx
    def _cal(m, e, u):
        if m._c is not None and m._c[0] is e and m._c[1] == u: return m._c[2]
        R = Modelo._cal(m, e, u) if None in m.G else [None] * m.p.nx; z = np.array([v for x in e.X for v in x] + [float(v) for v in u] + [v for x in e.U for v in x]); x = (z[m.C] - m.mx) / m.sx; D = (m.X - x) ** 2; L = m.X @ x + 1
        for j, g in enumerate(m.G):
            if g is None: continue
            l, a, b, s, Ki, al, y0, es = g; k = a * np.exp(-.5 * D @ l) + b * L; v = a + b * (x @ x + 1) - k @ (Ki @ k) + s; R[j] = (min(m.cota[1][j], max(m.cota[0][j], y0 + es * float(k @ al))), es * math.sqrt(max(v, s, 1e-12)), max(3., len(al) - 5.))
        m._c = (e, u, R); return R
    def texto(m): return 'sin ecuacion: lo parecido da parecido, mirando ' + ', '.join(m.p.nom(i) for i in m.C)
class Continuo:
    nombre = 'continuo'
    def aplica(s, forma): return 'real' in forma['salida']
    def _datos(s, E, forma):
        p = Plano(forma); d = Datos(E, p); d.lib = {}; n = len(d.Y); d.piso = n * (np.maximum(d.esc * 1e-6, 1e-9)) ** 2; lo, hi = np.full(p.nx, -np.inf), np.full(p.nx, np.inf)
        for j in range(p.nx):     # topes: el valor extremo exacto se repite
            if p.tipo[j] == 'entero': d.piso[j] = n * .01; continue
            if len(np.unique(d.Y[:, j])) > 8:
                v, c = np.unique(d.Y[:, j], return_counts=True); lim = max(2, 3 * np.median(c))
                if c[-1] >= lim: hi[j] = v[-1]
                if c[0] >= lim: lo[j] = v[0]
        d.cota = (lo, hi); return p, d
    def _leyes(s, d, p, j, fams, mem, fin, crea, quita=None):
        "por familia, [leyes de los primeros pasos..., ley principal] con su puntuacion comun: todas explican las mismas filas"
        B = (d.Y[:, j] < d.cota[1][j]) & (d.Y[:, j] > d.cota[0][j]); B = B if quita is None else B & ~quita; o = {}; pz = d.piso[j]; un = None
        for fam in fams:
            if fam != 'x' and time.process_time() > fin: break
            q = {'x': 0, 'x1': 1, 'x2': 2, 'mem': 0}[fam]; I = B & (d.tt >= q)
            if I.sum() < 6: continue
            c = [] 
            for l in busca(d, p, fam, j, I, mem, pz * I.mean(), fin, crea):
                ini = []; pt = l.ic; us = max([p.lag[k] for t in l.T for _, v, _ in t for k, _ in v if k < p.h0] or [0])
                for t in range(min(q, us) if us else 0):       # como arrancar cuando aun no hay pasado
                    a = B & (d.tt == t); na = int(a.sum())
                    if not na: ini.append(un or l); continue
                    y = d.Y[a, j]; Z = d.Z[a]; op = []
                    for z in [l] + ([un] if un else []): r = restos(z, Z, y); op.append((ic(float(r @ r), na, 0, 0., pz * na / len(B)), z, float(r @ r)))
                    if na >= 8: z = busca(d, p, 'x', j, a, mem, pz * na / len(B), 0, False)[0]; op.append((z.ic, z, None))
                    v, z, r2 = min(op, key=lambda g: g[0]); pt += v
                    if r2 is not None: z = z.copia(); z.coste = 0.; z.s2 = (max(r2, pz * na / len(B)) + 2 * l.s2) / (na + 2) if na > 3 else max(r2 / na, z.s2); z.nu = max(3., na); z.st = None
                    ini.append(z)
                for t in range(len(ini), q): a = B & (d.tt == t); r = restos(l, d.Z[a], d.Y[a, j]); pt += 0 if not a.any() else ic(float(r @ r), int(a.sum()), 0, 0., pz * a.mean())
                c.append((pt, ini + [l]))
            if fam == 'x': un = c[0][1][-1]
            o[fam] = sorted(c, key=lambda g: g[0])
        return o
    nota = None; mem = None
    def _todo(s, E, forma, memoria, segundos):
        ini = time.process_time()
        with np.errstate(all='ignore'): o = s._aj(E, forma, memoria, ini + .38 * segundos, ini + .62 * segundos)
        v = [(e, len(e)) for e in E]
        for m in o: m.viejo = v
        return o
    def ajusta(s, E, forma, memoria, segundos):
        s.mem = memoria; o = s._todo(E, forma, memoria, segundos)
        if s.nota is not None and o and s.nota[0] == [(id(e), len(e)) for e in E]:       # hubo alarma de cambio: solo se empieza de cero si lo nuevo lo exige
            _, s0, L, viejos, est = s.nota; s.nota = None
            if L + s._parte(o[0], viejos, E) + o[0].precio() > s0 - 4: return []
            est['cand'] = (est['cand'] if est['cambio'] else []) + o[:2]; est['cambio'] = True
        return o
    def _pasos(s, m, E):
        o = []
        for e in E:
            z = m.inicia(e[0][1]); l = []
            for u, x in e[1:]: l.append(m.logp(z, u, x)); z = m.avanza(z, u, x)
            o.append(np.array(l))
        return o
    def _parte(s, g, viejos, E):
        "lo mal que g explica lo nuevo (-2 log prob), dejando que el principio del primer episodio sea aun de la ley vieja"
        N = s._pasos(g, E); a, b = np.r_[0., np.cumsum(viejos)], np.r_[0., np.cumsum(N[0])]; return -2 * float((a + b[-1] - b).max() + sum(x.sum() for x in N[1:]))
    def _aj(s, E, forma, mem, fin, tope):
        p, d = s._datos(E, forma)
        if len(d.Y) < 6: return []
        t0 = time.process_time(); O = [s._leyes(d, p, j, FAM, mem, t0 + (fin - t0) * (j + 1) / p.nx, True) for j in range(p.nx)]; M = []
        cp = lambda q: [l.copia() for l in q]
        def anade(q, fam, K=None): m = Modelo(p, d, [cp(x) for x in q], fam, K=K); m.S = calibra(m, d, d.piso); M.append(m); return m
        todas = [sorted([(v, i, f) for f in o for i, (v, _) in enumerate(o[f])], key=lambda g: g[0]) for o in O]
        if any(not t for t in todas): return []
        toma = lambda j, g: O[j][g[2]][g[1]][1]; base = anade([toma(j, t[0]) for j, t in enumerate(todas)], 'mezcla')
        for f in FAM:
            if all(f in o for o in O): anade([o[f][0][1] for o in O], f)
        anade([toma(j, t[1] if len(t) > 1 else t[0]) for j, t in enumerate(todas)], 'segunda')
        # afinar todo junto, y separar el ruido de medida
        M.sort(key=lambda m: m.punt); fino = []
        def mete(m, K):
            try: g = ajuste_fino(m, d, K, tope)
            except np.linalg.LinAlgError: g = None
            if g is not None: g.S = calibra(g, d, d.piso); fino.append(g)
            return g
        for m in M[:2]:
            if time.process_time() < tope and any(k >= p.h0 or raro(t) for q in m.leyes for t in q[-1].T for _, v, _ in t for k, _ in v): mete(m, None)
        if M[0].leyes and max(math.sqrt(q[-1].s2) / e for q, e in zip(M[0].leyes, d.esc)) > 1e-4 and len(d.Y) >= 20:
            T0 = [()] + [(fac('id', i),) for i in [p.x(j) for j in range(p.nx)] + [p.u(k) for k in range(p.nu)]]; arr = M[:2] + [m for m in M[2:] if m.fam == 'x']
            if len(T0) < len(d.Y) / 4: arr.insert(1, anade([[hazley(T0, d.Z, d.Y[:, j], len(T0) * (math.log(len(d.Y)) + 2), d.piso[j])] for j in range(p.nx)], 'lineal'))     # todo lineal y con filtro: lo clasico
            fil = [g for m in arr for k0 in (.1, .7) if time.process_time() < tope for g in [mete(m, [k0] * p.nx)] if g is not None]
            for vuelta in range(2):
                if not fil or time.process_time() > tope: break
                g = min(fil, key=lambda m: m.punt); fil = []
                if g.punt < min(m.punt for m in M) or vuelta:          # con el estado limpio, volver a elegir los terminos
                    Z, col = d.Z, d.col; d.pone(g.S)
                    try:
                        O2 = [s._leyes(d, p, j, FAM, mem, tope, False) for j in range(p.nx)]; q = [min((c for f in o for c in o[f]), key=lambda c: c[0])[1] for o in O2]; m = Modelo(p, d, [cp(x) for x in q], 'filtro', K=g.K); g2 = mete(m, [min(.95, max(.05, k)) for k in g.K]); fil = [g2] if g2 is not None and g2.punt < g.punt - 2 else []
                    finally: d.Z, d.col = Z, col
        # si hay unos pocos datos disparatados, aprender sin ellos
        b = min(M, key=lambda m: m.punt); R = corre(b, d)[0][0][d.ok]; sm = 1.4826 * np.median(np.abs(R), 0) + 1e-9 * d.esc; Q = np.abs(R) > 7 * sm
        if len(R) > 40 and Q.any() and Q.mean(0).max() < .12 and time.process_time() < tope:
            q = []
            for j in range(p.nx): o = s._leyes(d, p, j, FAM, mem, tope, False, Q[:, j]); q.append(min((c for f in o for c in o[f]), key=lambda c: c[0])[1])
            m = anade(q, 'robusta'); m.punt = min(x.punt for x in M) + 1; m.pj = np.min([x.pj for x in M], 0) + 1
        M = sorted(M + fino, key=lambda m: m.punt); o = []; vis = []
        for m in M:        # dos leyes que dicen lo mismo ocupan un solo sitio
            r = corre(m, d)[0][0][d.ok] / np.array([math.sqrt(q[-1].s2) for q in m.leyes])
            if all(np.mean((r - v) ** 2) > .003 for v in vis): vis.append(r); o.append(m)
            if len(o) == 8: break
        for m in o: m.S = None; m._c = None
        g = None
        if COMITE and len(d.Y) >= 12 and time.process_time() < tope:
            g = Parecido(p, d, o[0], tope); g = g if g.pj.min() < 1e8 else None
        if len(o) + (g is not None) > 1 and COMITE:
            c = [m for m in o if m.punt < o[0].punt + 25 * p.nx][:5] + [g] * (g is not None); W = np.array([m.pj for m in c]); W = np.exp(-(W - W.min(0)) / 4); W /= W.sum(0); k = [i for i in range(len(c)) if W[i].max() > .02]; W = W[k] / W[k].sum(0); c = [c[i] for i in k]
            if c[0] is g: c, W = [o[0], g], np.r_[0 * W, W]
            if len(c) > 1: o = [Comite(c, W)] + o[:6] + [g] * (g is not None)
        return o
    def recuerda(s, m, E, mem):
        "guarda los papeles de los terminos comprobados, tambien los inventados"
        P = mem.setdefault('plantillas', {})
        for j, q in enumerate(m.leyes):
            l = q[-1]
            if math.sqrt(l.s2) > .5 * m.esc[j]: continue
            for t, w in zip(l.T, l.w):
                if t: k = plantilla(m.p, t, j); P[k] = P.get(k, 0) + 1
        mem['vistos'] = mem.get('vistos', 0) + 1
    def repara(s, m, E, forma, segundos):
        t = time.process_time(); uno = lambda x: x.ms[0] if isinstance(x, Comite) else x; est = m.__dict__.setdefault('est', dict(ley=uno(m), viejo=getattr(m, 'viejo', []), ult=[], cand=[], cambio=False)); ids = {id(e) for e in E}; ult = est['ult']
        if ult and id(ult[0][0]) != id(E[0]):       # otra alarma: lo aprendido entre medias tampoco se tira
            v = {id(e) for e, _ in est['viejo']}; est['viejo'] = (ult[1:] or ult) if est['cambio'] else est['viejo'] + [x for x in ult if id(x[0]) not in v]; W = [e[:n] for e, n in est['viejo'] if n > 1]; cd = [uno(x) for x in est['cand']]; cd = [x for x in cd if not isinstance(x, Parecido)][:4]
            if cd and W: est['ley'] = min(cd, key=lambda g: g.precio() - 2 * sum(float(x.sum()) for x in s._pasos(g, W)))
        m = est['ley']; est['ult'] = [(e, len(e)) for e in E]; viejo = [e[:n] for e, n in est['viejo'] if id(e) not in ids and n > 1]
        with np.errstate(all='ignore'): R = s._rep(m, E, forma, t + .25 * segundos)
        est['cand'], est['cambio'] = R, True
        for g in R: g.viejo = est['ult']
        if not viejo or not R: return R
        # cambio el mundo, o la ley era mala? se comparan las dos historias con todos los datos
        U = s._todo(viejo + E, forma, s.mem or {}, segundos - (time.process_time() - t) - .1)
        if not U: return R
        s0 = -2 * float(sum(x.sum() for x in s._pasos(U[0], viejo + E))) + U[0].precio(); L = -2 * float(sum(x.sum() for x in s._pasos(m, viejo))) + m.precio(); pv = s._pasos(m, E[:1])[0]; s1 = L + min(s._parte(g, pv, E) + g.precio() - m.precio() for g in R); s.nota = ([(id(e), len(e)) for e in E], s0, L, pv, est)
        if s1 >= s0 - 4: est['cand'], est['cambio'] = U, False
        return est['cand']
    def _repf(s, m, p, d, tau, s2, fin):
        "con filtro: probar cada numero de la ley por separado, corriendo la ley entera, y quedarse con el que mas arregla; luego otro si hace falta"
        I = d.ok.copy(); I[0, :tau] = False; n = int(I.sum()) * p.nx; g = m; o = []
        if n < 2: return []
        for vuelta in range(2):
            ls = [q[-1] for q in g.leyes]; Hs = [huecos([t if raro(t) else () for t in l.T]) for l in ls]; de = [(j, i) for j, l in enumerate(ls) for i in range(len(l.w) + len(Hs[j]))]; th = np.array([v for l, H in zip(ls, Hs) for v in list(l.w) + lee(l.T, H)]); k = len(th)
            if not k: break
            def arma(P):
                c = 0; L = []
                for q, l, H in zip(g.leyes, ls, Hs):
                    a = len(l.w); T = pon(l.T, H, [P[:, c + a + i, None] for i in range(len(H))]) if H else l.T; w = [P[:, c + i, None] for i in range(a)]; dl = {t: w[i] - l.w[i] for i, t in enumerate(l.T)}; c += a + len(H); L.append([(z.T, [v + dl.get(t, 0.) for t, v in zip(z.T, z.w)]) for z in q[:-1]] + [(T, w)])
                return L
            def f(x): P = np.repeat(th[None], k, 0); P[np.arange(k), np.arange(k)] = x; return (corre(m, d, arma(P), g.lam, g.K, tau)[0][:, I] / np.sqrt(s2)).reshape(k, -1)
            x = th.copy(); r = f(x); c = (r * r).sum(1); c0 = float(c[0]); JJ = np.ones(k)
            for _ in range(7):
                h = 1e-5 * (np.abs(x) + .01); J = (f(x + h) - r) / h[:, None]; JJ = (J * J).sum(1) + 1e-12; st = -(J * r).sum(1) / JJ
                for _ in range(3):
                    r2 = f(x + st); c2 = (r2 * r2).sum(1); b = c2 < c; x = np.where(b, x + st, x); r = np.where(b[:, None], r2, r); c = np.where(b, c2, c); st = np.where(b, 0., st / 4)
                    if not st.any(): break
                if time.process_time() > fin: break
            i = int(c.argmin())
            if c[i] > c0 - 6: break
            P = th[None].copy(); P[0, i] = x[i]; L = arma(P); u = lambda v: float(np.asarray(v).reshape(-1)[0]); N = Modelo(p, d, [[z.copia() for z in q] for q in g.leyes], m.fam, g.lam, g.K); N.raros = m.raros; N.cam = 'reparada: '; j, a = de[i]
            for z, (T, w) in zip(N.leyes[j], L[j]): z.T = [tuple((q, tuple((kk, u(v)) for kk, v in vv), u(cc)) for q, vv, cc in t) for t in T]; z.w = np.array([u(v) for v in w])
            z = N.leyes[j][-1]; z.coste += 6.
            if a < len(z.w): z.C = z.C.copy(); z.C[a, :] = 0; z.C[:, a] = 0; z.C[a, a] = 1 / (JJ[i] * s2[j])
            mal = max(1., float(c[i]) / max(1, n - 1 - vuelta))
            if mal > 1.7:
                for q in N.leyes:
                    for z in q: z.s2 *= mal; z.st = None
            o.insert(0, N); g = N
            if mal < 1.5 or time.process_time() > fin: break
        g = Modelo(p, d, [[z.copia() for z in q] for q in m.leyes], m.fam, m.lam, m.K); v = (corre(m, d, tau=tau)[0][0][I] ** 2).mean(0); g.raros = m.raros; g.cam = 'mas ruido: '
        for j, q in enumerate(g.leyes):
            for z in q: z.s2 = max(z.s2, float(v[j])); z.st = None
        return o + [g]
    def _rep(s, m, E, forma, fin):
        "busca el menor cambio (uno o dos numeros, o un termino) que explica lo nuevo; lo demas se queda como estaba"
        p, d = s._datos(E, forma)
        if len(d.Y) < 2: return []
        d.cota = m.cota; d.lo, d.hi = np.minimum(d.lo, m.lo), np.maximum(d.hi, m.hi); R, S = corre(m, d); R = R[0]; d.pone(S[0]); s2 = np.array([q[-1].s2 for q in m.leyes]); mal = (np.abs(R) / np.sqrt(s2) > 4).any(-1)[0] & d.ok[0]; tau = int(np.argmax(mal)) if mal.any() and d.ok[0].sum() > 3 else 0
        if m.K is not None: return s._repf(m, p, d, tau, s2, fin)
        I = d.ok.copy(); I[0, :tau] = False; I = I[d.ok]; R = R[d.ok][I]; Z = d.Z[I]; t = d.tt[I]; n = len(R); o = []
        if n < 2: return []
        for kmax in (1, 2, 3):
            leyes = []; hecho = False
            for j in range(p.nx):
                q = m.leyes[j]; l = q[-1]; J = t >= len(q) - 1; r = R[J, j]; nj = len(r)
                if nj < 2 or float(r @ r) / l.s2 < nj + 4 * math.sqrt(2 * nj): leyes.append([z.copia() for z in q]); continue
                Zj = Z[J]; y = d.Y[I][J, j]; H = huecos([x if raro(x) else () for x in l.T]); th = np.r_[l.w, lee(l.T, H)]; k = len(l.T)
                def f(P): T = pon(l.T, H, [P[:, k + i, None] for i in range(len(H))]) if H else l.T; return sum((P[:, i, None] * ev(x, Zj[None]) for i, x in enumerate(T)), np.zeros((len(P), nj)))
                h = 1e-5 * (np.abs(th) + .01); G = ((f(th[None] + np.diag(h)) - f(th[None])) / h[:, None]).T if len(th) else np.zeros((nj, 0)); fa = {0: 'x', 1: 'x1', 2: 'x2'}[len(q) - 1]; L = [x for x, _ in biblio(p, fa) if x not in l.T]; D = np.c_[G, np.stack([ev(x, Zj) for x in L], 1)]; D = np.where(np.isfinite(D), D, 0.)
                cos = np.r_[np.full(len(th), 1.5 * math.log(nj + 1) + 2 * math.log(len(th) + 1)), np.full(len(L), 1.5 * math.log(nj + 1) + 2 * math.log(len(L)) + 3)]; _, Sx, _ = elige(D, r, cos, min(kmax, max(1, nj - 1)), d.piso[j], l.s2, 2)
                if not Sx: leyes.append([z.copia() for z in q]); continue
                hecho = True; own = [i for i in Sx if i < len(th)]; new = [L[i - len(th)] for i in Sx if i >= len(th)]; de = np.linalg.lstsq(D[:, Sx], r, rcond=1e-10)[0]; N = [ev(x, Zj) for x in new]
                def res(P): A = np.repeat(th[None], len(P), 0); A[:, own] = P[:, :len(own)]; return f(A) + sum((P[:, len(own) + i, None] * v for i, v in enumerate(N)), np.zeros((len(P), nj))) - y
                x0 = np.r_[th[own] + [de[Sx.index(i)] for i in own], [de[Sx.index(i)] for i in Sx if i >= len(th)]]; x, rss = lm(res, x0, 8); th2 = th.copy(); th2[own] = x[:len(own)]; T = (pon(l.T, H, [float(v) for v in th2[k:]]) if H else list(l.T)) + new; w = np.r_[th2[:k], x[len(own):]]
                C = np.zeros((len(T),) * 2); C[:k, :k] = l.C; ix = [i for i in own if i < k] + [k + i for i in range(len(new))]
                if ix: C[ix, :] = 0; C[:, ix] = 0; C[np.ix_(ix, ix)] = cuad(np.stack([ev(T[i], Zj) for i in ix], 1), y)[1]
                nl = Ley(T, w, C, max(l.s2, rss / max(1, nj - len(Sx))), l.nu if rss < 3 * l.s2 * nj else max(2., nj - len(Sx)), l.coste + 4 * len(Sx)); dl = {x_: v - u for x_, v, u in zip(l.T, w, l.w)}; qs = []
                for z in q[:-1]:
                    z = z.copia(); z.w = np.array([v + dl.get(x_, 0.) for x_, v in zip(z.T, z.w)]); z.T = [T[l.T.index(x_)] if x_ in l.T else x_ for x_ in z.T]; a = t == len(qs)
                    if a.any(): rr = restos(z, Z[a], d.Y[I][a, j]); z.s2 = max(z.s2, float(rr @ rr) / a.sum())
                    qs.append(z)
                leyes.append(qs + [nl])
            if not hecho or time.process_time() > fin: break
            g = Modelo(p, d, leyes, m.fam, m.lam, m.K); g.raros = m.raros; g.cam = 'reparada: '; o.append(g)
        # tambien puede ser que solo haya cambiado el ruido
        g = Modelo(p, d, [[z.copia() for z in q] for q in m.leyes], m.fam, m.lam, m.K); v = (R * R).mean(0)
        for j, q in enumerate(g.leyes):
            for z in q: z.s2 = max(z.s2, float(v[j])); z.st = None
        g.cam = 'mas ruido: '; o.append(g); return o
LENGUAJES = [Continuo()]
