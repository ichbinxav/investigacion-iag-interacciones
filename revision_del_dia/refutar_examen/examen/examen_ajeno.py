"""Generador del examen ciego. vida(semilla, mundos=10) -> lista de dict(mundo, tipo, ajena, acciones_ajenas).
Cada vida: 5 mundos del catalogo y 5 con alguna ley ajena, en orden sorteado. Pensado para las semillas 0 a 59.
La descripcion de las familias esta en FAMILIAS.md, que se publica despues del examen."""
import os, sys, itertools as it
_COMUN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'comun')
if _COMUN not in sys.path: sys.path.append(_COMUN)
import numpy as np
from mundo import M, K, A, LEYES, RUIDOS, Mundo, MundoCatalogo, bolsa, efectos_catalogo, valor, tarea

RAIZ, RAIZ_PLAN, VIDAS = 88217, 88218, 60                    # raices propias, distintas de la publica
FAMILIAS = dict(F1='turnos', F2='mediana', F3='persigue', F4='bolsillo', F5='interruptor', F6='recuento',
                F7='apodo', F8='anterior', F9='trasvase', F10='humor', F11='acarreo', F12='puntero')
CODIGOS = tuple(FAMILIAS)
IGUAL = ('igual',)                                           # rama que deja la variable como esta

def _val(ley, s, t): return s[t] if ley is IGUAL or ley[0] == 'igual' else valor(ley, s)
def _signo(x): return (x > 0) - (x < 0)

# ---------- lo que hace cada ley ajena: (parametros, objetivo t, estado s, oculto local) -> [(variable, valor nuevo)] ----------
def _apodo(p, t, s, h):
    j, tabla = p
    return [(t, tabla[s[j]])]
def _persigue(p, t, s, h):
    j, modo = p; d = s[j] - s[t]
    if modo == 'acerca1': v = s[t] + _signo(d)
    elif modo == 'acerca2': v = s[t] + _signo(d) * min(2, abs(d))
    else: v = min(K - 1, max(0, s[t] - (_signo(d) or 1)))    # aleja: con empate baja; las paredes frenan
    return [(t, v)]
def _acarreo(p, t, s, h):
    i, j, q, signo = p; n = (K * s[i] + s[j] + signo * q) % (K * K)
    return [(i, n // K), (j, n % K)]
def _interruptor(p, t, s, h):
    cond, l1, l2 = p
    c = s[cond[1]] in cond[2] if cond[0] == 'en' else s[cond[1]] > s[cond[2]]
    return [(t, _val(l1 if c else l2, s, t))]
def _mediana(p, t, s, h):
    vs, c = p
    return [(t, (sorted(s[i] for i in vs)[len(vs) // 2] + c) % K)]
def _puntero(p, t, s, h):
    q, k, c = p
    return [(t, (s[(s[q] + k) % M] + c) % K)]
def _recuento(p, t, s, h):
    S, u, c = p
    return [(t, (u * s[t] + sum(x in S for x in s) + c) % K)]
def _trasvase(p, t, s, h):
    orden, d = p; x = [s[i] for i in orden]; g, m = max(x), min(x)
    a, b = orden[x.index(g)], orden[len(x) - 1 - x[::-1].index(m)]; q = min(d, g - m)
    return [(a, s[a] - q), (b, s[b] + q)] if q else []
def _turnos(p, t, s, h): return [(t, _val(p[h], s, t))]
def _anterior(p, t, s, h): return [(t, _val(p[1] if h else p[2], s, t))]
def _bolsillo(p, t, s, h): return [(t, (h + p[0]) % K)]
def _humor(p, t, s, h): return [(t, (valor(p[0], s) + p[1][h]) % K)]
HACE = dict(apodo=_apodo, persigue=_persigue, acarreo=_acarreo, interruptor=_interruptor, mediana=_mediana, puntero=_puntero,
            recuento=_recuento, trasvase=_trasvase, turnos=_turnos, anterior=_anterior, bolsillo=_bolsillo, humor=_humor)

def objetivos(fam, p, t):
    "variables que la ley ajena puede cambiar"
    return (p[0], p[1]) if fam == 'acarreo' else tuple(p[0]) if fam == 'trasvase' else (t,)

class MundoAjeno(Mundo):
    """efectos[a] = {variable: ley del catalogo} (en una accion ajena, solo su posible segunda variable).
    ajenas[a] = (parametros, objetivo). El estado oculto depende de la familia y tiene pocos valores."""
    def __init__(self, fam, efectos, ajenas, eps, extra=None):
        self.fam, self.efectos, self.ajenas, self.eps, self.extra = fam, efectos, ajenas, eps, extra
        self.orden = tuple(sorted(ajenas)); self.lugar = {a: n for n, a in enumerate(self.orden)}; self.hace = HACE[fam]
        self._toca = [tuple(dict.fromkeys(list(objetivos(fam, *ajenas[a]) if a in ajenas else ()) + [int(i) for i in efectos[a]])) for a in range(A)]
    def firma(self): return repr((self.fam, self.efectos, sorted(self.ajenas.items()), self.eps, self.extra))
    def tocadas(self, a): return self._toca[a]
    def oculto0(self, r):
        if self.fam in ('turnos', 'anterior'): return (0,) * len(self.orden)
        if self.fam == 'bolsillo': return self.extra
        if self.fam == 'humor': return int(r.integers(self.extra))
        return None
    def dinamica(self, s, a, h):
        s2 = list(s)
        for i, l in self.efectos[a].items(): s2[i] = valor(l, s)
        if a in self.ajenas:
            p, t = self.ajenas[a]
            for i, v in self.hace(p, t, s, h[self.lugar[a]] if type(h) is tuple else h): s2[i] = int(v)
        if self.fam == 'turnos' and a in self.ajenas:
            n = self.lugar[a]; h = h[:n] + ((h[n] + 1) % len(self.ajenas[a][0]),) + h[n + 1:]
        elif self.fam == 'anterior': h = tuple(int(a in self.ajenas[b][0][0]) for b in self.orden)
        elif self.fam == 'bolsillo' and a in self.ajenas: h = int(s[self.ajenas[a][1]])
        return tuple(s2), h

# ---------- sorteo de parametros ----------
def _elige(r, n, k): return tuple(int(x) for x in r.choice(n, k, replace=False))
def _ley(r, B): return B[int(r.integers(len(B)))] if r.random() < .6 else LEYES[int(r.integers(len(LEYES)))]
def _dos(r, B, quieta=.25):
    a = _ley(r, B); b = IGUAL if r.random() < quieta else _ley(r, B)
    return (a, b) if r.random() < .5 else (b, a)
def parametros(fam, r, B):
    "una ley ajena nueva de la familia; las piezas de catalogo salen de la bolsa de la vida o son nuevas"
    e = lambda n: int(r.integers(n))
    if fam == 'apodo':
        while True:
            f = _elige(r, K, K) if r.random() < .5 else tuple(e(K) for _ in range(K))
            if len(set(f)) >= 3 and max(sum(f[x] == (a * x + c) % K for x in range(K)) for a in range(K) for c in range(K)) <= 3: return e(M), f
    if fam == 'persigue': return e(M), ('acerca1', 'acerca2', 'aleja')[e(3)]
    if fam == 'acarreo': return (*_elige(r, M, 2), K * e(K) + 2 + e(2), 1 - 2 * e(2))
    if fam == 'interruptor':
        cond = ('en', e(M), tuple(sorted(_elige(r, K, 2 + e(2))))) if r.random() < .5 else ('mayor', *_elige(r, M, 2))
        return (cond, *_dos(r, B))
    if fam == 'mediana': return (tuple(sorted(_elige(r, M, 3))) if r.random() < .7 else tuple(range(M)), e(K))
    if fam == 'puntero': return e(M), e(M), e(K) if r.random() < .5 else 0
    if fam == 'recuento': return ((0, 1), (0, 1, 2), (3, 4), (2, 3, 4), (0, 2, 4), (1, 3))[e(6)], e(2), e(K)
    if fam == 'trasvase': return _elige(r, M, 3), 1 + e(2)
    if fam == 'turnos': return _dos(r, B) if r.random() < .7 else (_ley(r, B), _ley(r, B), _ley(r, B))
    if fam == 'anterior': return (tuple(sorted(_elige(r, A, 2 + e(2)))), *_dos(r, B))
    if fam == 'bolsillo': return (e(K) if r.random() < .5 else 0,)
    if fam == 'humor': return _ley(r, B), _elige(r, K, 3)
    raise ValueError(fam)

def _accion(fam, r, B, BA):
    "una accion ajena: (parametros, objetivo) y, a veces, una segunda variable con ley del catalogo"
    p = BA[int(r.integers(len(BA)))] if r.random() < .6 else parametros(fam, r, B)
    while True:
        t = int(r.integers(M))
        if fam != 'persigue' or t != p[0]: break
    ocupadas = objetivos(fam, p, t); e = {}
    if len(ocupadas) > 1: t = ocupadas[0]
    elif r.random() < .3:
        i = int(r.choice([x for x in range(M) if x != t])); l = _ley(r, B)
        if not (l[0] == 'lin' and l[1] == 1 and l[2] == i and l[3] == 0): e = {i: l}
    return (p, t), e

# ---------- filtro de calidad, con margen sobre lo que pide el examen ----------
def _bases(S):
    "valor (sin desplazamiento) de las 71 bases del catalogo en cada estado; la 0 de cada variable con factor 1 incluye «no cambia»"
    c = [a * S[:, i] for i in range(M) for a in range(1, K)]
    for i, j in it.combinations(range(M), 2):
        x, y = S[:, i], S[:, j]; c += [x + y, x - y, np.maximum(x, y), np.minimum(x, y), x * y]
    return np.array(c + [np.zeros(len(S), int)]) % K
def _fallo_catalogo(bases, y):
    "fraccion de fallos de la mejor de las 355 leyes"
    d = (y[None] - bases) % K
    return 1 - max((d == c).mean(1).max() for c in range(K))
def _malas(m, r, paseos=120, pasos=20):
    "acciones ajenas que cambian poco el estado o que alguna ley del catalogo imita demasiado bien"
    S, Y = [], {a: [] for a in m.orden}
    for _ in range(paseos):
        s, h = m.inicio(r)
        for _ in range(pasos):
            S.append(s)
            for a in m.orden: Y[a].append(m.dinamica(s, a, h)[0])
            s, h, _ = m.paso(s, int(r.integers(A)), h, r)
    S = np.array(S); bases = _bases(S); vistas, malas = set(), []
    for a in m.orden:
        y = np.array(Y[a]); igual = repr(m.ajenas[a]) in vistas; vistas.add(repr(m.ajenas[a]))
        if igual or (y != S).any(1).mean() < .38 or max(_fallo_catalogo(bases, y[:, i]) for i in m.tocadas(a)) < .34: malas.append(a)
    return malas
def mundo_ajeno(fam, r, B, BA):
    "el ruido y el numero de acciones ajenas se sortean antes de filtrar, para que el filtro no cambie su reparto"
    eps, n = float(r.choice(RUIDOS)), 1 + int(r.integers(3))
    extra = int(r.integers(K)) if fam == 'bolsillo' else 2 + int(r.integers(2)) if fam == 'humor' else None
    for _ in range(20):
        E = efectos_catalogo(r, B); X = {}; malas = sorted(_elige(r, A, n))
        for _ in range(60):
            for a in malas: X[a], E[a] = _accion(fam, r, B, BA)
            m = MundoAjeno(fam, [dict(e) for e in E], dict(X), eps, extra); malas = _malas(m, r)
            if not malas: break
        if not malas and all(tarea(m, r) is not None for _ in range(4)): return m
    raise RuntimeError('no sale un mundo valido')

# ---------- reparto: 12 familias x 25 mundos; en cada vida, una familia repetida y tres sueltas ----------
def _plan():
    r = np.random.default_rng(RAIZ_PLAN); F = [f for f in CODIGOS for _ in range(VIDAS // len(CODIGOS))]
    filas = [[F[i]] * 2 for i in r.permutation(VIDAS)]
    for _ in range(3):
        c = [F[i] for i in r.permutation(VIDAS)]
        while True:
            malas = [v for v in range(VIDAS) if c[v] in filas[v]]
            if not malas: break
            v, w = malas[0], int(r.integers(VIDAS)); c[v], c[w] = c[w], c[v]
        for v in range(VIDAS): filas[v].append(c[v])
    return filas
PLAN = _plan()

def vida(semilla, mundos=10):
    r = np.random.default_rng([RAIZ, semilla]); B = bolsa(r); nc = mundos - mundos // 2; fs = (PLAN[semilla % VIDAS] * mundos)[:mundos // 2]
    BA = {f: [parametros(FAMILIAS[f], r, B) for _ in range(2)] for f in dict.fromkeys(fs)}            # leyes ajenas que se repiten en la vida
    V = [dict(mundo=MundoCatalogo(efectos_catalogo(r, B), float(r.choice(RUIDOS))), tipo='catalogo', ajena=False, acciones_ajenas=[]) for _ in range(nc)]
    for f in fs:
        m = mundo_ajeno(FAMILIAS[f], r, B, BA[f]); V.append(dict(mundo=m, tipo=f, ajena=True, acciones_ajenas=list(m.orden)))
    return [V[int(i)] for i in r.permutation(len(V))]
