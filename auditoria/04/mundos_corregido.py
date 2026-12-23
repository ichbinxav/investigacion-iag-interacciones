"""Mundos de PRACTICA para construir la inventora (23-12-2026). Los escribe quien construye la maquina: NO son los de la prueba.
Biblioteca de una vida: 3 formulas encadenadas de 3 variables que no caben en el lenguaje de partida y 3 tablas cualesquiera de 2 variables.
Una ley es una funcion de (s, previo, accion previa, paso)."""
import os, sys, itertools as it
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'agente_conjunto', 'comun'))
import numpy as np
from mundo import Mundo, M, K, A, LEYES, BASES, RUIDOS, valor
F2 = {'+': lambda x, y: (x + y) % K, '-': lambda x, y: (x - y) % K, '*': lambda x, y: x * y % K, 'max': np.maximum, 'min': np.minimum}
R3 = np.stack(np.meshgrid(*[np.arange(K)] * 3, indexing='ij'), -1).reshape(-1, 3); R5 = np.array(list(it.product(range(K), repeat=M)))
def en_lenguaje(T):
    "True si el lenguaje de partida del motor ACTUAL dice la operacion entera (o el 95 %) sin aprender ninguna tabla: G(ley, ley) o una condicion entre dos leyes"
    import motor as N; n = T.ndim; R = np.stack(np.meshgrid(*[np.arange(K)] * n, indexing='ij'), -1).reshape(-1, n); X = np.zeros((len(R), 12), int); X[:, :n] = R; X[:, 5:10] = 5; X[:, 10] = 6
    y = T.reshape(-1); B = np.unique(N.base_vals(X)[:len(N.BAS)], axis=0)
    for q in range(K):
        if max((N.GG[:, B[i][None], B] == (y + q) % K).mean(-1).max() for i in range(len(B))) >= .95: return True
    C = N.cond_vals(X) > 0; E = ((B[:, None] + np.arange(K)[None, :, None]) % K == y).reshape(-1, len(y)).astype(float); a = (E @ C.T).max(0) + (E @ (~C).T).max(0); return bool(a.max() / len(y) >= .95)
def igual(S_, T):
    "la misma operacion salvo orden de variables, desplazamiento, signo o un disfraz. Auditoria 04: simetrica (antes igual(T-max, T) y igual(T, T-max) no coincidian)"
    return _igual(S_, T) or _igual(T, S_)
def _igual(S_, T):
    if S_.ndim != T.ndim: return False
    import motor as N; F = N.ALT[T.ndim]; t = T.reshape(-1)
    for p in it.permutations(range(T.ndim)):
        for g in (1, -1):
            d = (S_.reshape(-1) - g * T.transpose(p).reshape(-1) - g * F) % K
            if (d == d[:, :1]).all(1).any(): return True
            d = (S_.reshape(-1) - F - g * T.transpose(p).reshape(-1)) % K
            if (d == d[:, :1]).all(1).any(): return True
    return False
def depende(T): return all((np.diff(T, axis=j) % K != 0).any() for j in range(T.ndim))
def biblioteca(r, prohibidas=()):
    L = []; nueva = lambda T: not any(igual(T, q) for q in L + list(prohibidas)); q = list(F2)
    while len(L) < 3:
        x, y, z = R3.T; f, g, h = (F2[q[int(i)]] for i in r.integers(5, size=3)); w = [x, y, z, np.full(125, int(r.integers(1, K)))][int(r.integers(4))]
        T = (h(g(f(x, y), z), w) % K).reshape(K, K, K)
        if depende(T) and len(np.unique(T)) >= 3 and nueva(T) and not en_lenguaje(T): L.append(T)
    while len(L) < 6:
        T = r.integers(0, K, (K, K))
        if depende(T) and nueva(T) and not en_lenguaje(T): L.append(T)
    return L
def V(r, n): return [int(x) for x in r.choice(M, n, replace=False)]
def cat2(r): return LEYES[int(r.integers(20 * K, len(LEYES) - K))]                                  # ley del catalogo de dos variables
def cat(r): return LEYES[int(r.integers(len(LEYES) - K))]
def usa(T, v, c): return lambda s, p, pa, t: int(T[tuple(s[j] for j in v)] + c) % K
def cond(r):
    x, y = V(r, 2); th = int(r.integers(1, K)); return [lambda s, p, pa, t: s[x] >= th, lambda s, p, pa, t: s[x] == s[y], lambda s, p, pa, t: s[x] == th][int(r.integers(3))]
def mete(f, r, usados=None):
    "dentro de una ley mayor: G(operacion, ley del catalogo)"
    g = F2[list(F2)[int(r.integers(5))]]; u = cat2(r); h = lambda s, p, pa, t: int(g(f(s, p, pa, t), valor(u, s))) % K; h.par = u[:3]; return h
_FIJAS = [(tuple(int(x) for x in q[:5]), tuple(int(x) for x in q[5:10]), int(q[10] % 6), int(q[11] % 14)) for q in np.random.default_rng(5).integers(0, [K] * 10 + [6, 14], (400, 12))]
def huella(l): return tuple(int(l(*q)) % K for q in _FIJAS)
def solo(T, r): return usa(T, V(r, T.ndim), int(r.integers(K)))
def rama(T, r): f = solo(T, r); q = cond(r); l = cat(r); return lambda s, p, pa, t: f(s, p, pa, t) if q(s, p, pa, t) else valor(l, s)
def dentro(T, r):
    v = V(r, T.ndim); u = cat2(r); k = int(r.integers(T.ndim)); c = int(r.integers(K))
    f = lambda s, p, pa, t: int(T[tuple(valor(u, s) if q == k else s[j] for q, j in enumerate(v))] + c) % K; f.dentro = u[:3]; return f
def pasado(T, r):
    v = V(r, T.ndim); k = int(r.integers(T.ndim)); c = int(r.integers(K)); return lambda s, p, pa, t: int(T[tuple((p or s)[j] if q == k else s[j] for q, j in enumerate(v))] + c) % K
def reloj(T, r): f = solo(T, r); l = cat(r); return lambda s, p, pa, t: f(s, p, pa, t) if t % 2 else valor(l, s)
PAPELES = dict(solo=solo, rama=rama, dentro=dentro, pasado=pasado, reloj=reloj)
# sexto universo DE PRACTICA: papeles que no salen en la vida. El de la prueba de verdad lo elige otro y no esta aqui
def cadena(T, r, L): T2 = [q for q in L if q.ndim == 2][int(r.integers(3))]; x, y, *z = V(r, T.ndim + 1); c = int(r.integers(K)); return lambda s, p, pa, t: int(T[(int(T2[s[x], s[y]]),) + tuple(s[j] for j in z)] + c) % K
def indice(T, r, L): f = solo(T, r); return lambda s, p, pa, t: s[f(s, p, pa, t)]
def decide(T, r, L): f = solo(T, r); th = int(r.integers(1, K)); a, b = cat(r), cat(r); return lambda s, p, pa, t: valor(a if f(s, p, pa, t) >= th else b, s)
SEXTO = dict(cadena=cadena, indice=indice, decide=decide)
class Compuesto(Mundo):
    "h = (estado previo, accion previa, paso)"
    def __init__(s, E, eps): s.E, s.eps = E, eps
    def oculto0(s, r): return (None, 6, 0)
    def tocadas(s, a): return tuple(s.E[a])
    def dinamica(s, x, a, h):
        y = list(x)
        for i, l in s.E[a].items(): y[i] = valor(l, x) if isinstance(l, tuple) else int(l(x, *h)) % K
        return tuple(y), (x, a, h[2] + 1)
def efectos(r):
    E = []
    for a in range(A):
        e = {}
        for i in r.choice(M, 1 + int(r.random() < .4), replace=False):
            l = LEYES[int(r.integers(len(LEYES)))]
            while l == ('lin', 1, int(i), 0): l = LEYES[int(r.integers(len(LEYES)))]
            e[int(i)] = l
        E.append(e)
    return E
def ajena(m, r, acc, n=300):
    "la mejor ley del catalogo falla al menos el 25 % en paseos al azar"
    D = {a: [] for a in acc}
    while min(len(d) for d in D.values()) < n // 3:
        s, h = m.inicio(r)
        for _ in range(20):
            a = int(r.integers(A)); q, h2 = m.dinamica(s, a, h)
            if a in D: D[a].append((s, q))
            s, h = q, h2
    for a in acc:
        X = np.array([d[0] for d in D[a]]); Y = np.array([d[1] for d in D[a]])
        for i in m.tocadas(a):
            if callable(m.E[a][i]):
                b = 0
                for o, p, q in BASES: v = p * X[:, q] if o == 'lin' else 0 * X[:, 0] if o == 'cte' else dict(suma=X[:, p] + X[:, q], resta=X[:, p] - X[:, q], max=np.maximum(X[:, p], X[:, q]), min=np.minimum(X[:, p], X[:, q]), prod=X[:, p] * X[:, q])[o]; b = max(b, np.bincount((Y[:, i] - v) % K, minlength=K).max())
                if b > .75 * len(X): return False
    return True
def mundo_con(r, hace, tipo, n=2):
    while True:
        E = efectos(r); acc = sorted(int(x) for x in r.choice(A, n, replace=False))
        for a in acc: E[a][sorted(E[a])[0]] = hace(r)
        m = Compuesto(E, float(r.choice(RUIDOS)))
        if ajena(m, r, acc): return dict(mundo=m, tipo=tipo, ajena=True, acciones_ajenas=acc)
def vida(v, n=100, con=True, raiz=8100, prohibidas=()):
    """con=False: vida sin biblioteca (cada uso, una operacion nueva). Devuelve mundos, biblioteca y 'vistas': huellas de leyes ajenas ya usadas y parejas (operacion, ley que la acompana)"""
    r = np.random.default_rng([raiz, v]); L = biblioteca(r, prohibidas); P = list(PAPELES); t = [P[k % 5] for k in range(int(.6 * n))] + ['catalogo'] * int(.25 * n); t += ['tirar'] * (n - len(t)); out = []; vistas = set()
    for q in r.permutation(len(t)):
        q = t[q]
        if q == 'catalogo': out.append(dict(mundo=Compuesto(efectos(r), float(r.choice(RUIDOS))), tipo=q, ajena=False, acciones_ajenas=[])); continue
        def hace(r, q=q):
            while True:
                k = int(r.integers(6)); T = L[k] if q != 'tirar' and con else biblioteca(r)[k]; f = PAPELES[q if q != 'tirar' else P[int(r.integers(5))]](T, r); de = getattr(f, 'dentro', None); f = mete(f, r) if r.random() < .5 else f; z = huella(f)
                if z not in vistas:
                    vistas.add(z)
                    if hasattr(f, 'par') and q != 'tirar': vistas.add((k, f.par))
                    if de and q != 'tirar': vistas.add((k, de))
                    return f
        out.append(mundo_con(r, hace, q))
    return out, L, vistas
def cerca(v, L, vistas, n=12, con=True):
    "paso 1: la operacion dentro de una ley mayor con una companera con la que no salio en la vida; las seis operaciones por turnos"
    r = np.random.default_rng([8200, v]); turno = it.count(); base = [0]
    def hace(r):
        k = (base[0] + next(turno) % 2) % 6                                                        # un mundo rechazado repite sus dos operaciones
        while True:
            f = mete(solo(L[k] if con else biblioteca(r)[k], r), r)
            if (k, f.par) not in vistas and huella(f) not in vistas: return f
    o = []
    for q in range(n): base[0] = 2 * q; o.append(mundo_con(r, hace, 'cerca'))
    return o
def sexto(v, L, tipo, n=12): r = np.random.default_rng([8300, v]); turno = it.count(); return [mundo_con(r, lambda r, q=q: SEXTO[tipo](L[(2 * q + next(turno) % 2) % 6], r, L), 'sexto_' + tipo) for q in range(n)]
def ajena_a(v, L, candidatas, n):
    "la primera otra vida cuya biblioteca no comparte ninguna operacion con L"
    for o in candidatas:
        if o != v and not any(igual(a, b) for a in vida(o, 0)[1] for b in L): return o
    raise ValueError('ninguna vida sin operaciones en comun')
