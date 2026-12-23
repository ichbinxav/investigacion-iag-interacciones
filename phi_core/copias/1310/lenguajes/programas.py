"""Lenguaje PROGRAMAS: mundos sin estado, la salida es una funcion entera de mandos enteros.
Un programa es un arbol de tuplas: ('x',i) ('c',v) (op,a,b) ('si',c,a,b) ('lin',p,((monomio,coef),...),c) ('tab',a,((v,y),...),resto).
Busca: lo recordado -> lineales y polinomios por eliminacion mod p -> banco de programas pequenos (dos que dan lo mismo en los datos son uno)
-> encontrar la otra mitad (y-a, y^a...) por huella -> condiciones -> retocar un trozo -> si nada cuadra, arboles con probabilidades honradas.
Tolera ruido porque todo se puntua por longitud de codigo (fallos + tamano), nunca exigiendo acierto perfecto."""
import math, time, itertools
import numpy as np
I = np.int64; TOPE = 10 ** 9; GRANDE = 10007
def _mod(a, b): return a % b if b > 0 else 0
def _div(a, b): return a // b if b > 0 else 0
def _nm(a, b): q = b > 0; return np.where(q, a % np.where(q, b, 1), 0)
def _nd(a, b): q = b > 0; return np.where(q, a // np.where(q, b, 1), 0)
OPS = {'+': np.add, '-': np.subtract, '*': np.multiply, 'min': np.minimum, 'max': np.maximum, '^': np.bitwise_xor, '&': np.bitwise_and, '|': np.bitwise_or,
       '%': _nm, '//': _nd, '<': lambda a, b: (a < b).astype(I), '==': lambda a, b: (a == b).astype(I), 'dist': lambda a, b: abs(a - b)}
NOM = list(OPS); CONM = {'+', '*', 'min', 'max', '^', '&', '|', '==', 'dist'}
_C = [0., 0.]
def empieza(): _C[:] = time.process_time(), time.perf_counter(); return 0.
def reloj():
    "segundos de procesador (como los cuenta el examinador del nucleo), para que el resultado no dependa de lo ocupado que este el portatil; tope: 4 veces mas en reloj de pared"
    return max(time.process_time() - _C[0], (time.perf_counter() - _C[1]) / 4)
# ---------- programas
def ev(t, X, ruta=None, H=None):
    "valor en todas las filas; si hay ruta, ese nodo vale H (muchas alternativas a la vez, una por fila de H)"
    if ruta == (): return H
    f = lambda i: ev(t[i], X, ruta[1:] if ruta and ruta[0] == i else None, H)
    o = t[0]
    if o == 'x': return X[:, t[1]]
    if o == 'c': return np.full(len(X), t[1], I)
    if o == 'lin':
        r = np.full(len(X), t[3], I)
        for m, c in t[2]: r = r + c * X[:, list(m)].prod(1)
        return r % t[1] if t[1] else r
    if o == 'si': return np.where(f(1) != 0, f(2), f(3))
    if o == 'tab':
        a = f(1); r = np.full(a.shape, t[3], I)
        for v, y in t[2]: r[a == v] = y
        return r
    return OPS[o](f(1), f(2))
def texto(t):
    "sirve para leer y tambien para ejecutar en Python"
    o = t[0]
    if o == 'x': return f'x{t[1]}'
    if o == 'c': return str(t[1]) if t[1] >= 0 else f'({t[1]})'
    if o == 'lin':
        s = '+'.join([('' if c == 1 else f'{c}*') + '*'.join(f'x{i}' for i in m) for m, c in t[2]] + ([str(t[3])] if t[3] or not t[2] else [])).replace('+-', '-'); return f'(({s})%{t[1]})' if t[1] else f'({s})'
    if o == 'si': return f'({texto(t[2])} if {texto(t[1])} else {texto(t[3])})'
    if o == 'tab': return '{' + ','.join(f'{v}:{y}' for v, y in t[2]) + '}.get(' + texto(t[1]) + f',{t[3]})'
    a, b = texto(t[1]), texto(t[2])
    if o in ('min', 'max'): return f'{o}({a},{b})'
    if o == 'dist': return f'abs({a}-{b})'
    if o in ('<', '=='): return f'(+({a}{o}{b}))'
    if o in ('%', '//') and not (t[2][0] == 'c' and t[2][1] > 0): return f'{"_mod" if o == "%" else "_div"}({a},{b})'
    return f'({a}{o}{b})'
def hijos(t): return [] if t[0] in ('x', 'c', 'lin') else [1] if t[0] == 'tab' else list(range(1, len(t)))
def nodos(t, r=()):
    yield r, t
    for i in hijos(t): yield from nodos(t[i], r + (i,))
def pon(t, r, n): return n if not r else t[:r[0]] + (pon(t[r[0]], r[1:], n),) + t[r[0] + 1:]
def abre(t):
    "una suma entera corta escrita como arbol, para poder cambiarle trozos"
    if t[0] == 'lin' and not t[1] and 0 < len(t[2]) <= 4:
        r = None
        for m, c in sorted(t[2], key=lambda z: -z[1]):
            x = ('x', m[0])
            for i in m[1:]: x = ('*', x, ('x', i))
            if r is None: r = x if c == 1 else ('*', ('c', c), x)
            else: x = x if abs(c) == 1 else ('*', ('c', abs(c)), x); r = ('+' if c > 0 else '-', r, x)
        return ('+', r, ('c', t[3])) if t[3] else r
    return tuple(abre(x) if i in hijos(t) else x for i, x in enumerate(t))
def bits(t, k):
    o = t[0]; b = math.log2(k + 1)
    if o == 'x': return 1 + b
    if o == 'c': return 2 + 2 * math.log2(1 + abs(t[1]))
    if o == 'lin':   # lo mas corto: decir solo los terminos que hay, o la lista entera de coeficientes
        g = max([len(m) for m, _ in t[2]], default=0); D = math.comb(k + g, g); lp = math.log2(t[1]) if t[1] else 0; mc = max([abs(c) for _, c in t[2]] + [abs(t[3]), 1])
        return 4 + g + (min(lp, 3) if t[1] else 1) + min(D * (lp or math.log2(2 * mc + 1)), (lp or 1 + 2 * math.log2(1 + abs(t[3]))) + sum(1 + len(m) * b + (lp or 1 + 2 * math.log2(1 + abs(c))) for m, c in t[2]))
    if o == 'tab': return 4 + bits(t[1], k) + sum(1 + math.log2(2 + abs(y)) for _, y in t[2])
    return 3.7 + sum(bits(t[i], k) for i in hijos(t))
# ---------- cabezas: dan la probabilidad de una salida
DUDA = (-4., 6., .9)   # calibrado con mundos de practica: ver Prog.pon
class Prog:
    "programa + ruido: acierta con 1-e; si falla, o un valor de los que se ven o uno cercano. Suma 1 sobre los enteros"
    def __init__(s, t, X, y, k, extra=0.):
        s.t = t; s.bits = bits(t, k) + extra; s.f = eval('lambda ' + ','.join(f'x{i}' for i in range(k)) + ':' + texto(t), {'_mod': _mod, '_div': _div}); s.pon(X, y)
    def pon(s, X, y):
        p = ev(s.t, X); m = p != y; n, e = len(y), int(m.sum()); v, c = np.unique(y, return_counts=True); s.q = {int(a): b / n for a, b in zip(v, c)}; s.err = e / n
        # un programa largo ajustado a pocos datos falla mas de lo que ensena: si los bits que ahorra (g) son pocos, puede ser casualidad y entonces falla como quien no sabe
        x = e / n; g = _info(y) - s.bits - (n * (-x * math.log2(x + 1e-12) - (1 - x) * math.log2(1 - x + 1e-12)) + e * math.log2(len(v) + 1)); s.g = g; s.ba = 1 - c.max() / n
        d = 1 / (1 + math.exp(min(50, (g - DUDA[0]) / DUDA[1]))); s.e = min(.95, (e + .5) / (n + 1) * (1 - d) + d * max(x, DUDA[2] * s.ba + (1 - DUDA[2]) * x)); s.w = np.ones(3) / 3; s.ro = 1 - 1 / (int(y.max()) - int(y.min()) + 2)
        if e:
            R = np.array([s._tres(int(a), int(b)) for a, b in zip(p[m], y[m])])
            for _ in range(4): Z = R * s.w; s.w = (1 + (Z / (Z.sum(1, keepdims=True) + 1e-300)).sum(0)) / (3 + e)
    def _tres(s, p, o):
        "si falla: un valor de los ya vistos, uno pegado al previsto, o cualquiera a la escala de los datos. Cada columna suma 1"
        z = 1 - s.q.get(p, 0.); d = min(5000, abs(o - p)); return s.q.get(o, 0.) / z if z > 1e-9 else 0., .5 ** min(60, d) / 2, (1 - s.ro) * s.ro ** (d - 1) / 2
    def pred(s, u): return int(s.f(*u))
    def lp(s, u, o):
        p = int(s.f(*u))
        if o == p: return math.log(1 - s.e)
        w, t = s.w, s._tres(p, o); n = 1. if s.q.get(p, 0.) < 1 - 1e-9 else 1 - w[0]
        return math.log(s.e * float(w[0] * t[0] + w[1] * t[1] + w[2] * t[2]) / float(n) + 1e-13)
    def texto(s): return texto(s.t) + (f' [falla {s.err:.0%}]' if s.err else '')
def _info(y): n = len(y); c = np.unique(y, return_counts=True)[1] / n; return float(-n * (c * np.log2(c)).sum())
class Bosque:
    "sin formula: varios arboles sobre preguntas sencillas, mezclados con lo ya visto en esa misma entrada"
    bits = 30.; err = None; t = None
    def __init__(s, P, asts, X, y, r, k, alfa=((1., 1.),), n=6):
        s.v = np.unique(y); Y = (y[:, None] == s.v).astype(np.float32); s.a = alfa; s.k = k; s.pre = {}; s.asts = asts; s.vistos = {}; s.cache = {}
        for u, a in zip(map(tuple, X.tolist()), Y): s.vistos[u] = s.vistos.get(u, 0) + a
        s.base = (Y.sum(0) + .5) / (len(y) + .5 * (len(s.v) + 1)); s.ar = []
        for _ in range(n): c = np.flatnonzero(r.random(len(P)) < .6) if n > 1 and len(P) > 3 else np.arange(len(P)); s.ar.append(s._crece(P[c].astype(np.float32), c, Y, np.arange(len(y)), s.base, 0))
    def _crece(s, P, c, Y, f, pa, h):
        n = Y[f].sum(0); q = (n + 1. * pa) / (len(f) + 1.)
        if h > 8 or len(f) < 4 or n.max() == len(f) or not len(c): return q
        A = P[:, f] @ Y[f]; B = n - A; a, b = A.sum(1), B.sum(1); g = (A * np.log(A + 1e-9)).sum(1) - a * np.log(a + 1e-9) + (B * np.log(B + 1e-9)).sum(1) - b * np.log(b + 1e-9); g[(a < 2) | (b < 2)] = -1e9; j = int(g.argmax())
        if g[j] - (n * np.log(n + 1e-9)).sum() + len(f) * math.log(len(f)) < 3.: return q
        m = P[j, f] > 0; return (int(c[j]), s._crece(P, c, Y, f[m], q, h + 1), s._crece(P, c, Y, f[~m], q, h + 1))
    def dist(s, u):
        d = s.cache.get(u)
        if d is None:
            d = 0.; memo = {}
            for t in s.ar:
                while isinstance(t, tuple):
                    j = t[0]
                    if j not in memo:
                        if j not in s.pre: s.pre[j] = eval('lambda ' + ','.join(f'x{i}' for i in range(s.k)) + ':' + texto(s.asts[j]), {'_mod': _mod, '_div': _div})
                        memo[j] = s.pre[j](*u)
                    t = t[1] if memo[j] else t[2]
                d = d + t
            d = d / len(s.ar); c = s.vistos.get(u)
            if c is not None: d = sum(w * (c + a * d) / (c.sum() + a) for a, w in s.a)   # mezcla de grados de confianza en lo ya visto
            s.cache[u] = d
        return d
    def pred(s, u): return int(s.v[int(s.dist(tuple(u)).argmax())])
    def lp(s, u, o):
        d = s.dist(tuple(u)); j = np.searchsorted(s.v, o)
        if j < len(s.v) and s.v[j] == o: return math.log(float(d[j]) + 1e-13)
        a, b = int(s.v[0]), int(s.v[-1]); h = b - a + 1 - len(s.v); r = max(1e-13, 1 - float(d.sum()))   # nunca visto: la mitad para los huecos de en medio, la mitad para fuera, a la escala de los datos
        if a < o < b: return math.log(r * .5 / h + 1e-13)
        ro = 1 - 1 / (b - a + 2); return math.log(r * (.5 if h else 1.) * (1 - ro) * ro ** min(5000, (a - o if o < a else o - b) - 1) / 2 + 1e-13)
    def texto(s): return 'sin formula (arboles)'
class Modelo:
    def __init__(s, cab): s.cab = cab; s.bits = float(sum(c.bits for c in cab))
    def inicia(s, o): return None
    def avanza(s, z, u, o): return None
    def predice(s, z, u): return tuple(c.pred(u) for c in s.cab)
    def logp(s, z, u, o): return max(-30., sum(c.lp(u, int(x)) for c, x in zip(s.cab, o)))
    def texto(s): return '; '.join(f'y{j}={c.texto()}' for j, c in enumerate(s.cab))
# ---------- banco de programas pequenos
class Banco:
    "filas = programas, columnas = datos. Cada fila guarda como se hizo; el arbol se construye solo si hace falta"
    def __init__(s, X, r, tope): s.X = X; s.n, s.k = X.shape; s.h = r.integers(1, 2 ** 62, s.n, dtype=I) | 1; s.V = np.zeros((0, s.n), I); s.B = np.zeros(0); s.D = np.zeros((0, 3), I); s.H = np.zeros(0, I); s.base = []; s.tope = tope
    def mete(s, V, B, D):
        "anade solo comportamientos nuevos; devuelve sus indices"
        ok = np.abs(V).max(1) < TOPE; V, B, D = V[ok], B[ok], D[ok]
        if not len(V): return np.arange(0)
        o = np.argsort(B, kind='stable'); H = V[o] @ s.h; _, j = np.unique(H, return_index=True); o = o[np.sort(j)]; H = V[o] @ s.h; nue = ~np.isin(H, s.H); o, H = o[nue], H[nue]; q = max(0, s.tope - len(s.B)); o, H = o[:q], H[:q]
        a = len(s.B); s.V = np.concatenate([s.V, V[o]]); s.B = np.concatenate([s.B, B[o]]); s.D = np.concatenate([s.D, D[o]]); s.H = np.concatenate([s.H, H]); return np.arange(a, len(s.B))
    def arboles(s, L, extra=None):
        if not L: return np.arange(0)
        a = len(s.base); s.base += L; V = np.array([np.broadcast_to(ev(t, s.X), (s.n,)) for t in L], I); return s.mete(V, np.array([bits(t, s.k) for t in L]) if extra is None else np.array(extra, float), np.array([(-1, a + i, 0) for i in range(len(L))], I))
    def cruza(s, A, C, ops, fin, igual=False, max_=9000):
        "todos los a op c, por trozos y mirando el reloj"
        R = []
        if not len(A) or not len(C): return np.arange(0)
        i, j = (x.ravel() for x in np.meshgrid(A, C, indexing='ij'))
        if igual: q = i < j; i, j = i[q], j[q]
        if len(i) > max_: q = np.argsort(s.B[i] + s.B[j], kind='stable')[:max_]; i, j = i[q], j[q]
        for o in ops:
            if reloj() > fin or len(s.B) >= s.tope: break
            for a, b in ((i, j),) if o in CONM or not igual else ((i, j), (j, i)): R.append(s.mete(OPS[o](s.V[a], s.V[b]), s.B[a] + s.B[b] + 3.7, np.stack([np.full(len(a), NOM.index(o)), a, b], 1)))
        return np.concatenate(R) if R else np.arange(0)
    def ast(s, i): o, a, b = s.D[i]; return s.base[a] if o < 0 else (NOM[o], s.ast(a), s.ast(b))
def monomios(k, g, binario): f = itertools.combinations if binario else itertools.combinations_with_replacement; return [m for d in range(1, g + 1) for m in f(range(k), d)]
_INV = {}
def _inv(p):
    if p not in _INV: _INV[p] = np.array([pow(a, -1, p) if math.gcd(a, p) == 1 else 0 for a in range(p)], I)
    return _INV[p]
def elimina(F, y, p, S):
    "resuelve y = F c mod p en muchos grupos de filas S a la vez (Gauss). Las columnas sin pivote quedan a cero"
    T, R = S.shape; d = F.shape[1]; A = np.concatenate([F[S], y[S][..., None]], 2) % p; inv = _inv(p); g = np.zeros(T, int); piv = np.full((T, d), -1); t = np.arange(T); fil = np.arange(R)
    for c in range(d):
        q = (inv[A[:, :, c]] > 0) & (fil[None] >= g[:, None]); hay = q.any(1)
        if not hay.any(): continue
        tt = t[hay]; f = q[hay].argmax(1); gg = g[hay]; tmp = A[tt, f].copy(); A[tt, f] = A[tt, gg]; tmp = tmp * inv[tmp[:, c]][:, None] % p; A[tt, gg] = tmp
        m = A[tt, :, c].copy(); m[np.arange(len(tt)), gg] = 0; A[tt] = (A[tt] - m[:, :, None] * tmp[:, None, :]) % p; piv[tt, c] = gg; g[hay] += 1
        if (g >= R).all(): break
        g = np.minimum(g, R - 1) if (g >= R).any() else g
    C = np.where(piv >= 0, A[t[:, None], np.maximum(piv, 0), -1], 0); return C
# ---------- busqueda para una salida
class Meta:
    def __init__(s, y, X, k):
        s.y, s.X, s.k, s.n = y, X, k, len(y); s.val, c = np.unique(y, return_counts=True); s.lv = math.log2(len(s.val) + 1); s.top = {}; s.bin = set(s.val.tolist()) <= {0, 1}; s.inf = _info(y)
        q = int(np.quantile(y, .97, method='lower')) if y.min() >= 0 or np.quantile(y, .03) >= 0 else -1; m = int(y.max()); s.ps = [p for p in dict.fromkeys([m + 1, q + 1, m + 2]) if 2 <= p <= 64] if q >= 0 else []
        if s.bin: s.ps = [2]
    def largo(s, e):
        p = np.clip(e / s.n, 1e-9, 1 - 1e-9); return s.n * (-p * np.log2(p) - (1 - p) * np.log2(1 - p)) * (p < .5) + s.n * (p >= .5) + e * s.lv
    def mete(s, t, v=None, extra=None):
        v = ev(t, s.X) if v is None else v; b = bits(t, s.k) if extra is None else extra; e = int((v != s.y).sum()); q = float(s.largo(e)) + b; h = v.tobytes()
        if h not in s.top or s.top[h][0] > q: s.top[h] = (q, t, e, b)
    def bloque(s, E, B, hacer, m=6):
        "de muchos candidatos (fallos E, bits B) construye solo los mejores"
        q = s.largo(E) + B; j = np.argpartition(q, m)[:m] if len(q) > m else range(len(q))
        for i in j: s.mete(hacer(int(i)))
    def orden(s): return sorted(s.top.values(), key=lambda z: z[0])
    def listo(s): b = min(s.top.values(), key=lambda z: z[0], default=None); return b is not None and b[2] == 0 and b[3] + 12 < s.inf
    # -- lineales y polinomios
    def lineal(s, r, fin, binario, C=None):
        y, n, k = s.y, s.n, s.k; L = []; ps = [2] if s.bin else s.ps[:2] + [GRANDE]
        for p in ps:
            for g in (1, 2, 3):
                M = monomios(k, g, binario)
                if len(M) > min(64, n - 4) or reloj() > fin: break
                F = np.stack([s.X[:, list(m)].prod(1) for m in M] + [np.ones(n, I)], 1); R = min(n, len(M) + 5); T = 48 if len(M) < 30 and not s.bin else 90 if len(M) < 50 and s.bin else 24; S = np.argsort(r.random((T, n)), 1)[:, :R]
                if g == 1 and C is not None:   # tambien dentro de cada caso de una condicion sencilla
                    for c in C:
                        f = np.flatnonzero(c)
                        if len(f) >= k + 3: S = np.concatenate([S, r.choice(f, (3, R))])
                K = elimina(F, y, p, S)
                if g == 1 and not binario and k < 6 and n > k + 4: K = np.concatenate([K, elimina(F, y, p, r.integers(0, n, (900, k + 2)))])   # grupos minimos: basta que caigan todos en el mismo caso de una formula a trozos
                K = np.unique(K, axis=0)
                if p == GRANDE: K = np.where(K > p // 2, K - p, K); K = K[np.abs(K).max(1) < 300]
                if not len(K): continue
                P = F @ K.T
                if p != GRANDE: P %= p
                E = (P != y[:, None]).sum(0); o = np.argsort(E + .01 * (K != 0).sum(1), kind='stable')[:14]; hecho = False
                for i in o:
                    t = ('lin', 0 if p == GRANDE else p, tuple((m, int(c)) for m, c in zip(M, K[i, :-1]) if c), int(K[i, -1])); s.mete(t, P[:, i].copy()); hecho |= E[i] == 0
                    if g == 1: L.append(t)
                if hecho: break
        if not s.bin and len(s.val) > 4 and not binario:   # division entera de un polinomio: minimos cuadrados y coeficientes que se vuelven enteros al multiplicar por q
            for g in (1, 2):
                M = monomios(k, g, False); F = np.stack([s.X[:, list(m)].prod(1) for m in M] + [np.ones(n, I)], 1).astype(float); f = np.arange(n)
                if len(M) > min(40, n // 2): break
                for _ in range(4): w = np.linalg.lstsq(F[f], y[f], rcond=None)[0]; e = abs(F @ w - y); f = np.flatnonzero(e <= max(1., 2.5 * np.median(e)))
                for q in range(2, 11):
                    K = np.rint(w[:-1] * q).astype(I)
                    if abs(w[:-1] * q - K).max() > .3 or abs(K).max() > 100: continue
                    P = F[:, :-1].astype(I) @ K; h = int(round(w[-1] * q + (q - 1) / 2))
                    for a in range(h - 2, h + 3): s.mete(('//', ('lin', 0, tuple((m, int(z)) for m, z in zip(M, K) if z), a), ('c', q)), (P + a) // q)
        if s.bin and not binario or s.bin and k > 3:
            for cl in (1., .5):   # todas las filas, y luego las cercanas a la frontera
                F = np.concatenate([s.X, np.ones((n, 1), I)], 1).astype(float); f = np.arange(n)
                for _ in range(3):
                    w = np.linalg.lstsq(F[f].T @ F[f] + .01 * np.eye(k + 1), F[f].T @ (2. * y[f] - 1), rcond=None)[0]; f = np.argsort(abs(F @ w))[:max(2 * k + 6, int(cl * n))]
                m = abs(w[:-1]).max()
                if m > 0:
                    for e in (1, 2, 3, 4, 5): c = np.rint(w[:-1] / m * e).astype(int); L.append(('lin', 0, tuple(((i,), int(a)) for i, a in enumerate(c) if a), 0))
        return L
    # -- un bloque del banco contra la salida: igual, modulo p, tabla y umbral
    def mira(s, b, J, r):
        if not len(J): return
        V, B, y = b.V[J], b.B[J], s.y; s.bloque((V != y).sum(1), B, lambda i: b.ast(J[i]))
        for p in s.ps[:2]:
            if not s.bin or p > 2: s.bloque((V % p != y).sum(1), B + 6, lambda i, p=p: ('%', b.ast(J[i]), ('c', p)))
        if len(s.val) <= 12:
            lo = V.min(1); pe = np.flatnonzero((V.max(1) - lo < 10) & (V.max(1) > lo))
            if len(pe):
                W = V[pe] - lo[pe, None]; Y = (y[:, None] == s.val).astype(np.float32); G = np.stack([(W == c).astype(np.float32) @ Y for c in range(int(W.max()) + 1)], 1); mx = G.max(2); ac = mx.sum(1); hay = (G.sum(2) > 0).sum(1)
                def tabla(i):
                    g = G[i]; w = g.sum(1) > 0; a = g.argmax(1)[w]; q = np.flatnonzero(np.diff(a))
                    if s.bin and len(q) == 1:
                        h = int(np.flatnonzero(w)[q[0]] + lo[pe[i]]); x = b.ast(J[pe[i]]); return ('<', ('c', h), x) if s.val[a[-1]] else ('<', x, ('c', h + 1))
                    z = int(s.val[int(np.bincount(g.argmax(1)[g.sum(1) > 0]).argmax())]); return ('tab', b.ast(J[pe[i]]), tuple((int(c + lo[pe[i]]), int(s.val[g[c].argmax()])) for c in range(len(g)) if g[c].sum() > 0 and int(s.val[g[c].argmax()]) != z), z)
                s.bloque(s.n - ac, B[pe] + 4 + np.where(s.bin & ((np.diff(G.argmax(2), axis=1) != 0).sum(1) <= 1), 3, hay * (1 + s.lv) * .7), tabla)
        if s.bin and 0 < y.sum() < s.n:   # umbral en valores de rango grande: se busca en grupos pequenos (quiza sin ruido) y se comprueba en todo
            gr = np.flatnonzero(V.max(1) - V.min(1) >= 10)
            if len(gr):
                W = V[gr]; U, Z = np.flatnonzero(y), np.flatnonzero(1 - y)
                for _ in range(4):
                    a, c = W[:, r.choice(U, min(14, len(U)), False)], W[:, r.choice(Z, min(14, len(Z)), False)]
                    for sg in (1, -1):
                        t = (c * sg).max(1); u = (a * sg).min(1); q = np.flatnonzero(u > t)
                        if len(q): h = (u[q] + t[q]) // 2; e = ((W[q] * sg > h[:, None]) != y).sum(1); s.bloque(e, B[gr[q]] + 10, lambda i: ('<', ('c', int(h[i])), b.ast(J[gr[q[i]]])) if sg > 0 else ('<', b.ast(J[gr[q[i]]]), ('c', int(-h[i]))), 3)
    # -- encontrar la otra mitad por huella
    def mitades(s, b, r, fin):
        y = s.y; H = max(.3, s.inf / s.n); m = min(s.n, int(34 / H) + 2); J = np.argsort(b.B, kind='stable')[:14000]; V = b.V[J]; ps = [0] + [p for p in s.ps[:1] if not s.bin]
        for _ in range(1 if m == s.n else 5):
            f = np.sort(r.permutation(s.n)[:m]); h = b.h[:m]; W, yy = V[:, f], y[f]
            for p in ps:
                K = ((W % p) if p else W) @ h; o = np.argsort(K); Ks = K[o]
                for op in ('+', '-', '^', '*') if not p else ('+', '-', '*'):
                    if reloj() > fin: return
                    g = np.ones(len(W), bool)
                    if op == '+': N = yy - W
                    elif op == '-': N = W - yy
                    elif op == '^': N = yy ^ W
                    elif p: iv = _inv(p)[W % p]; g = (iv > 0).all(1); N = yy * iv
                    else: g = (W != 0).all(1); Q = np.where(W == 0, 1, W); g &= (yy % Q == 0).all(1); N = yy // Q
                    if p: N = N % p
                    N = N @ h; q = np.minimum(np.searchsorted(Ks, N), len(Ks) - 1); i = np.flatnonzero((Ks[q] == N) & g)[:1500]
                    if not len(i): continue
                    j = o[q[i]]; R = OPS[op](V[i], V[j]); R = R % p if p else R
                    def hacer(z): t = (op, b.ast(J[i[z]]), b.ast(J[j[z]])); return ('%', t, ('c', p)) if p else t
                    s.bloque((R != y).sum(1), b.B[J[i]] + b.B[J[j]] + 4 + 6 * (p > 0), hacer)
    # -- condiciones: que pregunta c hace que un programa acierte cuando c y otro cuando no c
    def condiciones(s, b, fin, extra=(), nc=1400, nv=3500):
        y = s.y; O = np.argsort(b.B, kind='stable'); bo = O[(b.V[O].min(1) >= 0) & (b.V[O].max(1) == 1) & (b.V[O].min(1) != b.V[O].max(1))]; z = b.V[bo] ^ b.V[bo][:, :1]; bo = bo[np.sort(np.unique(z @ b.h, return_index=True)[1])][:nc]; ig = np.concatenate([np.array(extra, int), O[:15000]]) if len(extra) else O[:15000]
        M = b.V[ig] == y; H = np.unique(M @ b.h, return_index=True)[1]; H = np.sort(H); ig, M = ig[H], M[H]; q = np.argsort(b.B[ig] - 1.5 * M.sum(1) * s.lv, kind='stable')[:nv]; ig = ig[q]; M = M[q].astype(np.float32); Bv = b.B[ig]; Cb = b.V[bo].astype(np.float32); Bc = b.B[bo]
        if not len(bo) or not len(ig): return
        for op, D in (('min', b.V[ig] >= y), ('max', b.V[ig] <= y)):   # y = min(a,b): los dos por encima y en cada dato uno de los dos justo
            z = np.flatnonzero((D.mean(1) > .85) & (M.mean(1) > .04))[:1200]
            if len(z) < 2 or s.bin: continue
            U = M[z] * D[z]; a = U.sum(1); q = a[:, None] + a - U @ U.T; e = s.n - q; q = s.largo(np.maximum(e, 0)) + Bv[z][:, None] + Bv[z]
            for i in np.argpartition(q.ravel(), min(6, q.size - 1))[:6]: i, j = divmod(int(i), len(z)); s.mete((op, b.ast(ig[z[i]]), b.ast(ig[z[j]])))
        def rec(f, h, monta, gasto):
            "f = filas aun sin explicar"
            if reloj() > fin or len(f) < 6 or s.listo(): return
            G = Cb[:, f] @ M[:, f].T; tot = M[:, f].sum(1); w = s.lv + 1; a1 = (G * w - Bv).argmax(1); G2 = tot - G; a0 = (G2 * w - Bv).argmax(1); z = np.arange(len(bo)); nc = Cb[:, f].sum(1); e = len(f) - G[z, a1] - G2[z, a0]; tb = Bc + Bv[a1] + Bv[a0] + 3.7; fuera = s.n - len(f)
            q = s.largo(e) + tb
            for i in np.argsort(q)[:5]: s.mete(monta(('si', b.ast(bo[i]), b.ast(ig[a1[i]]), b.ast(ig[a0[i]]))))
            if h >= 2: return
            # un lado puro y grande: se fija y se busca el resto
            c = []
            for lado, (g, a, m) in enumerate(((G[z, a1], a1, nc), (G2[z, a0], a0, len(f) - nc))):
                pu = np.where((m >= max(4, .12 * len(f))) & (m <= len(f) - 4), g * w - (m - g) * 6 - Bc - Bv[a], -1e9); c += [(pu[i], lado, i, a[i]) for i in np.argsort(-pu)[:3] if pu[i] > 0]
            for _, lado, i, a in sorted(c, key=lambda x: -x[0])[:3 if h == 0 else 1]:
                ca, va = b.ast(bo[i]), b.ast(ig[a]); m = Cb[i, f] > 0
                rec(f[~m] if lado == 0 else f[m], h + 1, (lambda t, ca=ca, va=va, l=lado: monta(('si', ca, va, t) if l == 0 else ('si', ca, t, va))), 0)
        rec(np.arange(s.n), 0, lambda t: t, 0)
    # -- retocar: cambiar un trozo del programa por cualquier programa pequeno del banco
    def retoca(s, t, b, J, base=None, m=4, fin=1e18):
        "base = bits del programa del que se parte si ya estaba comprobado (entonces solo se paga el cambio)"
        L = list(nodos(t)); lr = math.log2(len(L) + 1); y = s.y; bt = bits(t, s.k)
        for ruta, nd in L:
            if reloj() > fin: return
            if ruta or nd[0] == 'lin':
                V = ev(t, s.X, ruta, b.V[J]); V = np.broadcast_to(V, (len(J), s.n)); Bq = (b.B[J] + base + lr) if base is not None else bt - bits(nd, s.k) + b.B[J]; E = (V != y).sum(1); q = s.largo(E) + Bq
                for i in np.argsort(q)[:m]: s.mete(pon(t, ruta, b.ast(J[i])), V[i].copy(), float(Bq[i]))
            if nd[0] in OPS:
                a, c = ev(nd[1], s.X), ev(nd[2], s.X); V = np.stack([OPS[o](a, c) for o in NOM] + [OPS[o](c, a) for o in ('-', '%', '//', '<')]); T = [(o, nd[1], nd[2]) for o in NOM] + [(o, nd[2], nd[1]) for o in ('-', '%', '//', '<')]
            elif nd[0] == 'lin':
                T = []; p = nd[1]; v0 = ev(nd, s.X); cs = range(p) if p and p <= 20 else range(-8, 9)
                for i, (mo, c) in enumerate(nd[2]): T += [nd[:2] + (nd[2][:i] + (((mo, d if p else c + d),) if (d if p else c + d) else ()) + nd[2][i + 1:], nd[3]) for d in cs]
                T += [nd[:2] + (nd[2][:i] + ((tuple(sorted(mo[:a] + (v,) + mo[a + 1:])), c),) + nd[2][i + 1:], nd[3]) for i, (mo, c) in enumerate(nd[2]) for a in range(len(mo)) for v in range(s.k) if v != mo[a]]   # el mismo termino con otro mando
                T += [nd[:2] + (nd[2] + (((v,), d),), nd[3]) for v in range(s.k) if ((v,)) not in [z[0] for z in nd[2]] for d in ((1, 2, -1) if not p else range(1, min(p, 8)))]
                T += [nd[:3] + (d if p else nd[3] + d,) for d in cs] + [(nd[0], d, nd[2], nd[3]) for d in range(2, 14) if p]; V = np.stack([ev(x, s.X) for x in T])
            elif nd[0] == 'tab':
                a = ev(nd[1], s.X); T = [nd[:2] + (tuple(z for z in nd[2] if z[0] != v) + ((int(v), int(w)),), nd[3]) for v in np.unique(a)[:12] for w in s.val[:12]]; V = np.stack([ev(x, s.X) for x in T])
            else: continue
            V = np.where(np.abs(V) < TOPE, V, TOPE); R = np.broadcast_to(ev(t, s.X, ruta, V), (len(V), s.n)); E = (R != y).sum(1); Bq = np.array([(base + lr + 5) if base is not None else bt - bits(nd, s.k) + bits(x, s.k) for x in T]); q = s.largo(E) + Bq
            for i in np.argsort(q)[:m]: s.mete(pon(t, ruta, T[i]), R[i].copy(), float(Bq[i]))
# ---------- biblioteca de macros
def plantilla(t):
    "cambia los mandos por huecos numerados segun aparecen"
    d = {}
    def f(t):
        if t[0] == 'x': return ('x', d.setdefault(t[1], len(d)))
        if t[0] == 'lin': return t[:2] + (tuple((tuple(d.setdefault(i, len(d)) for i in m), c) for m, c in t[2]), t[3])
        return tuple(f(x) if isinstance(x, tuple) and i in hijos(t) else x for i, x in enumerate(t))
    return f(t), len(d)
def llena(t, a):
    if t[0] == 'x': return ('x', a[t[1]])
    if t[0] == 'lin': return t[:2] + (tuple((tuple(sorted(a[i] for i in m)), c) for m, c in t[2]), t[3])
    return tuple(llena(x, a) if i in hijos(t) else x for i, x in enumerate(t))
def talla(t): return sum(1 + (len(n[2]) if n[0] == 'lin' else 0) for _, n in nodos(t))
class Programas:
    nombre = 'programas'
    def __init__(s, tope=22000, macros=True): s.tope, s.macros = tope, macros
    def aplica(s, forma): return len(forma['entrada']) > 0 and all(e for _, _, e in forma['entrada']) and all(t == 'entero' for t in forma['salida'])
    def _datos(s, historia): P = [(u, o) for e in historia for u, o in e[1:]]; return np.array([u for u, _ in P], I).reshape(len(P), -1), np.array([o for _, o in P], I).reshape(len(P), -1)
    def _semilla(s, X, r, fin, forma, tope):
        "banco inicial: mandos, constantes y resumenes de todos los mandos"
        k = X.shape[1]; b = Banco(X, r, tope); x0 = b.arboles([('x', i) for i in range(k)]); hi = max(max(abs(a), abs(c)) for a, c, _ in forma['entrada']); cs = b.arboles([('c', v) for v in range(0, min(12, hi + 1) + 1)] + [('c', v) for v in (-1, 16)]); ag = []
        if k > 2:
            for o in ('+', 'max', 'min', '^', '*'):
                t = ('x', 0)
                for i in range(1, k): t = (o, t, ('x', i))
                ag.append(t if o != '+' else ('lin', 0, tuple(((i,), 1) for i in range(k)), 0))
        return b, x0, cs, b.arboles(ag, [8.] * len(ag))
    def _macros(s, b, mem, k, r):
        "macros mas usadas primero y con tope: como mucho 1200 filas (menos del 6% del banco), asi no encarecen la busqueda si no sirven"
        L, B, S = [], [], []; Q = sorted(mem.get('macros', {}).items(), key=lambda z: -(z[1][0] + .5) / (z[1][1] + 2)); tot = sum(z[1][0] + .5 for z in Q)
        for (t, h), (uso, int_) in Q[:40]:
            if h > k or (int_ > 10 and uso / int_ < .08): continue
            A = list(itertools.permutations(range(k), h)) if math.perm(k, h) <= 400 else [tuple(r.permutation(k)[:h].tolist()) for _ in range(200)]
            A = A[:max(0, 1200 - len(L))]; N = [llena(t, a) for a in A]; L += N; B += [3 + math.log2(tot / (uso + .5)) + h * math.log2(k + 1)] * len(N); S += N[:1]
        return b.arboles(L, B), S[:8]
    def ajusta(s, historia, forma, memoria, segundos):
        t0 = empieza(); fin = t0 + min(1., .67 * segundos); X, Y = s._datos(historia); N, k = X.shape
        if N < 4: return []
        r = np.random.default_rng([3, N]); f = r.permutation(N)[:360]; Xb, Yb = X[f], Y[f]; q = Yb.shape[1]; binario = all(a >= 0 and c <= 1 for a, c, _ in forma['entrada'])
        me = [Meta(Yb[:, j], Xb, k) for j in range(q)]; b, x0, cs, ag = s._semilla(Xb, r, fin, forma, s.tope); usa = s.macros and memoria is not None
        # 1. lo de hace un momento y lo que aprendio en otros universos
        ma = np.arange(0)
        if usa:
            for j, L in enumerate(memoria.get('ultimo', [])[:q]):
                for t in L:
                    if all(n[0] != 'x' or n[1] < k for _, n in nodos(t)) and all(max(m) < k for _, n in nodos(t) if n[0] == 'lin' for m, _ in n[2]): me[j].mete(t)
            ma, sem = s._macros(b, memoria, k, r)
            for m in me: m.mira(b, ma, r)
        falta = lambda: [m for m in me if not m.listo()]
        # 2. eliminacion, tambien dentro de casos sencillos
        lin = {}
        if falta():
            u = b.cruza(x0, cs, ('<', '==', '%'), fin) if not binario else np.arange(0); pr = b.cruza(x0, x0, ('<',), fin, igual=True); C = b.V[np.concatenate([pr, x0, u])]; C = C[(C.min(1) >= 0) & (C.max(1) == 1)][:60]; C = np.concatenate([C, 1 - C]) if len(C) else None
            for m in falta(): lin[id(m)] = m.lineal(r, t0 + (fin - t0) * .35, binario, C)
        # 3. banco por capas, de lo barato a lo caro; se mira cada capa contra todas las salidas que faltan
        if falta():
            for m in falta(): m.mira(b, np.arange(len(b.B)), r)
            corte = t0 + (fin - t0) * .55; li = b.arboles([t for m in falta() for t in (lambda Z: sorted(Z, key=lambda t: int((ev(t, Xb) != m.y).sum()))[:12] + [t for t in Z[-10:] if m.bin])(lin.get(id(m), []))]); todas = tuple(NOM); cort = ('%', '//', '<', '==', '+', '-', '*', 'min', 'max', '&')
            def capa(*a, **g):
                if not falta() or reloj() > corte: return np.arange(0)
                J = b.cruza(*a, **g)
                for m in falta(): m.mira(b, J, r)
                return J
            dos = capa(x0, x0, todas, corte, igual=True); uno = np.concatenate([np.arange(0) if binario else u, capa(x0, cs, todas, corte)])
            for m in falta(): m.condiciones(b, reloj() + .12 * (fin - t0) / q, li, 300, 700)   # primera pasada barata: preguntas y casos sencillos
            ba = np.concatenate([dos, ag, li, ma[:200]]); capa(ba, cs, cort, corte, max_=5000); tres = capa(ba, x0, todas, corte, max_=3500); capa(uno, x0, todas, corte, max_=2500); capa(uno, uno, ('&', '|', '+', '^', '*'), corte, igual=True, max_=3000); capa(dos, dos, ('&', '|', '^', '+', '*', '<', '=='), corte, igual=True, max_=2500)
            # 4. la otra mitad, condiciones y retoques, repartiendo el tiempo entre las salidas que faltan
            for i, m in enumerate(me):
                if m.listo(): continue
                for z in me[:i]:   # una salida puede usar el programa de otra ya resuelta
                    if z.listo(): m.mira(b, b.arboles([z.orden()[0][1]], [6.]), r)
                t1 = reloj(); fi = t1 + (fin - .12 * (fin - t0) - t1) / max(1, sum(not w.listo() for w in me[i:])); m.mitades(b, r, t1 + .3 * (fi - t1))
                if not m.listo(): m.condiciones(b, t1 + .7 * (fi - t1), np.flatnonzero(b.D[:, 0] < 0)[-60:])
                J = np.argsort(b.B, kind='stable')[:350]; hechos = set()
                if usa:
                    for t in sem:
                        if reloj() < fi and not m.listo(): m.retoca(t, b, J, fin=fi)
                while reloj() < fi and not m.listo():
                    c = [z[1] for z in m.orden()[:8] if z[1] not in hechos and talla(z[1]) < 40]
                    if not c: break
                    hechos.add(c[0]); m.retoca(c[0], b, J, fin=fi); a = abre(c[0])
                    if a != c[0]: m.retoca(a, b, J, fin=fi)
        # 5. cabezas: programas con su ruido medido en TODOS los datos, y arboles si no hay formula exacta
        cab = []; pre = np.flatnonzero((b.V.min(1) >= 0) & (b.V.max(1) == 1)); pre = pre[np.argsort(b.B[pre], kind='stable')[:300]]; asts = None
        for j, m in enumerate(me):
            L = []; vis = set()
            for z in m.orden()[:20]:
                if len(L) >= 6: break
                if z[1] in vis or z[2] / m.n > .9: continue
                vis.add(z[1]); L.append((z[0], Prog(z[1], X, Y[:, j], k)))
            if (not m.listo() or not L) and len(pre) and reloj() < fin + .1 and (len(m.val) <= 24 or not L or L[0][1].err > .3):
                asts = asts or [b.ast(i) for i in pre]; P = b.V[pre]; h = m.n * 3 // 4; mej = (1e18, ((1., 1.),))
                if m.n >= 16 and reloj() < fin + .05:   # cuanto fiarse de lo visto en la misma entrada: se decide con datos apartados
                    w = Bosque(P[:, :h], asts, Xb[:h], m.y[:h], r, k, n=3); z = []
                    for a in (.1, .5, 2., 20.): w.a = ((a, 1.),); w.cache = {}; e = np.array([-w.lp(u, int(o)) for u, o in zip(Xb[h:].tolist(), m.y[h:])]); z.append((e.sum(), (e.mean() + e.std() / math.sqrt(len(e))) * m.n / math.log(2), a))
                    q0 = np.exp(min(x[0] for x in z) - np.array([x[0] for x in z])); q0 = (q0 / q0.sum() + .1) / 1.4; mej = (min(x[1] for x in z), tuple((x[2], float(g)) for x, g in zip(z, q0)))
                L.append((mej[0] + 10, Bosque(P, asts, Xb, m.y, r, k, mej[1], 6 if len(m.val) <= 24 and reloj() < fin + .08 else 2)))
            if not L: L.append((0., Bosque(b.V[:1], [b.ast(0)], Xb, m.y, r, k, n=1)))
            L.sort(key=lambda z: z[0]); cab.append(L)
        if usa: memoria['ultimo'] = [[c.t for _, c in L if c.t is not None][:3] for L in cab]
        # 6. la mejor cabeza de cada salida, y luego cambiando una por vez la que menos cuesta cambiar
        O = [[L[0][1] for L in cab]]; V = sorted((L[i][0] - L[0][0], j, i) for j, L in enumerate(cab) for i in range(1, len(L)))
        for _, j, i in V[:7]: c = list(O[0]); c[j] = cab[j][i][1]; O.append(c)
        return [Modelo(c) for c in O]
    def recuerda(s, modelo, historia, memoria):
        "guarda como macros los trozos utiles de los programas comprobados, y lleva la cuenta de cuantas veces sirven"
        M = memoria.setdefault('macros', {}); T = set()
        for c in modelo.cab:
            if c.t is None or c.err > .35: continue
            for _, n in nodos(c.t):
                if 3 <= talla(n) <= 16:
                    t, h = plantilla(n)
                    if 1 <= h <= 4: T.add((t, h))
        for m in M: M[m][1] += 1
        for t in T: M.setdefault(t, [0, 1])[0] += 1
        if len(M) > 60:
            for m in sorted(M, key=lambda z: (M[z][0] + .5) / (M[z][1] + 2))[:len(M) - 60]: del M[m]
    def repara(s, modelo, historia, forma, segundos):
        "el mundo ha cambiado: se busca que UN trozo del programa hay que cambiar; con pocos datos basta porque solo se paga el cambio"
        t0 = empieza(); fin = t0 + min(1., .7 * segundos); X, Y = s._datos(historia); N, k = X.shape
        if N < 3: return []
        X, Y = X[-360:], Y[-360:]; r = np.random.default_rng([4, N]); b, x0, cs, ag = s._semilla(X, r, fin, forma, 4000); b.cruza(x0, cs, tuple(NOM), fin, max_=1500); b.cruza(x0, x0, tuple(NOM), fin, igual=True); J = np.argsort(b.B, kind='stable')[:1500]; cab = []
        for j, c in enumerate(modelo.cab):
            if c.t is None: cab.append([(0., c)]); continue
            m = Meta(Y[:, j], X, k); m.mete(c.t, None, 1.)
            if m.orden()[0][2] > .5 * c.err * N + .5:
                C = [ev(n[1], X) != 0 for _, n in nodos(c.t) if n[0] == 'si']; C = np.array(C + [~z for z in C]).astype(I) if C else None   # si una rama lineal ha cambiado, se resuelve de nuevo solo con sus datos
                li = b.arboles(sorted(set(m.lineal(r, fin / 2, all(a >= 0 and h <= 1 for a, h, _ in forma['entrada']), C)), key=lambda t: int((ev(t, X) != m.y).sum()))[:12]) if N > k + 3 else J[:0]
                m.retoca(c.t, b, np.concatenate([J, li]), 3., fin=fin)
                if abre(c.t) != c.t: m.retoca(abre(c.t), b, J, 3., fin=fin)
            if m.orden()[0][2] > max(1, 2 * c.err * N) and N >= 12:
                for z in m.orden()[:6]:
                    if reloj() < fin and m.orden()[0][2] > 2 * c.err * N: m.retoca(abre(z[1]), b, J[:600], z[3], fin=fin)
            L = []
            for z in m.orden()[:5]: p = Prog(z[1], X, Y[:, j], k); p.bits = z[3]; p.pon(X, Y[:, j]); L.append((z[0], p))
            cab.append(L)
        O = [[L[0][1] for L in cab]]; V = sorted((L[i][0] - L[0][0], j, i) for j, L in enumerate(cab) for i in range(1, len(L)))
        for _, j, i in V[:6]: c = list(O[0]); c[j] = cab[j][i][1]; O.append(c)
        return [Modelo(c) for c in O]
LENGUAJES = [Programas()]
