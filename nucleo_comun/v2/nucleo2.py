"""Núcleo común, versión 2: APRENDER Y CERTIFICAR. No conoce ninguna aplicación y acepta los adaptadores de la versión 1 sin cambios.

aprende() devuelve la política más barata entre las que superan una prueba de riesgo. Prueba tres escalones (ver APRENDER.md):
  fijas     familias de un rasgo fijadas sin datos (y las propuestas por quien escribe el adaptador): se prueban con TODOS los casos;
  elegidas  reglas de dos rasgos (umbral de un rasgo según otro) elegidas con el primer 20 % de los casos: se prueban con el 80 % restante;
  aprendida parada óptima hacia atrás con árboles potenciados, ajustada con el primer 40 %: se prueba con el 60 % restante.
Cada sucesión de políticas se recorre en orden fijo, de la más segura a la más barata, y se corta en el primer suspenso.
techo() da el suelo certificado de coste: cuánto margen queda, antes de construir nada."""
import json, math, random
import numpy as np

REPARTO = dict(fijas=1 / 4, elegidas=3 / 8, aprendida=3 / 8)   # del margen delta. Fijado antes de ver ningún dato
PARTES = (.2, .4)                                              # fracción de casos que elige reglas y fracción que ajusta la política aprendida


class Adaptador:
    """Contrato (el mismo de la versión 1). Los estados son de la aplicación: el núcleo no mira dentro."""
    nombre = '?'
    exacto = False                                # True: solo se puede parar cuando el resultado ya es seguro (puede_parar)
    def inicio(self, caso): raise NotImplementedError             # estado sin haber consultado nada
    def acciones(self, estado): raise NotImplementedError         # [(nombre, coste >= 0)]; [] si no queda nada; la primera es la habitual
    def aplica(self, estado, accion): raise NotImplementedError   # estado NUEVO tras consultar; no cambia el anterior
    def rasgos(self, estado): raise NotImplementedError           # tupla de números que resumen lo conocido (siempre la misma longitud)
    def puede_parar(self, estado): return True
    def unidades(self, estado): return 0          # trabajo ya resuelto, si el caso es un tramo de un proceso continuo
    def fallo(self, estado): raise NotImplementedError            # > 0 si parar aquí sería un error. Solo para aprender y auditar


class Nodo:
    """Un estado de un caso. z es el sorteo del caso (uniforme en [0,1), el mismo en todos sus pasos): deshace los empates de las reglas."""
    __slots__ = ('e', 'x', 'acc', 'para', 'f', 'u', 'n', 'g', 'h', 'z')
    def __init__(s, ad, e, n=0, g=0.0, conoce=True, z=None):
        s.e, s.n, s.g, s.h, s.z = e, n, g, {}, random.random() if z is None else z
        s.acc = ad.acciones(e); s.para = bool(ad.puede_parar(e)) or not s.acc
        s.x = tuple(map(float, ad.rasgos(e))) + (float(n), float(s.acc[0][1] if s.acc else 0))
        s.f = float(ad.fallo(e)) if conoce and s.para else 1.0; s.u = ad.unidades(e)
    def hijo(s, ad, a, conoce=True):
        if a not in s.h: s.h[a] = Nodo(ad, ad.aplica(s.e, a), s.n + 1, s.g + dict(s.acc)[a], conoce, s.z)
        return s.h[a]


def raiz(ad, caso, z=None, conoce=True): return Nodo(ad, ad.inicio(caso), 0, 0.0, conoce, z)
def raices(ad, casos, semilla=0): r = random.Random(f'sorteo-{semilla}'); return [raiz(ad, c, r.random()) for c in casos]


# ---------------------------------------------------------------- cuentas de riesgo, siempre en logaritmos (no se desbordan)
def _logpmf(n, p, hasta):
    """log P(Bin(n,p) = j) para j = 0..hasta."""
    j = np.arange(hasta + 1.0)
    return n * math.log1p(-p) + np.concatenate([[0.0], np.cumsum(np.log((n - j[:-1]) / (j[:-1] + 1)))]) + j * (math.log(p) - math.log1p(-p))


def cota(fallos, n, delta):
    """Límite superior exacto (Clopper-Pearson) del riesgo con confianza 1-delta."""
    fallos = int(math.ceil(fallos - 1e-9))
    if fallos >= n: return 1.0
    lo, hi, ld = fallos / n, 1.0, math.log(delta)
    for _ in range(60):
        p = (lo + hi) / 2
        if p >= 1: break
        lp = _logpmf(n, p, fallos); m = lp.max(); lo, hi = (p, hi) if m + math.log(np.exp(lp - m).sum()) > ld else (lo, p)
    return hi


_K = {}
def k_max(n, r, d):
    """Mayor k con P(Bin(n,r) <= k) <= d; -1 si ni k = 0 vale. «fallos <= k_max» equivale a «cota(fallos, n, d) <= r»."""
    if (n, r, d) not in _K: _K[n, r, d] = -1 if n <= 0 or d <= 0 else int(np.searchsorted(np.logaddexp.accumulate(_logpmf(n, r, n)), math.log(d), side='right')) - 1
    return _K[n, r, d]


# ---------------------------------------------------------------- árboles potenciados guardados como listas (la política es JSON y no necesita scikit-learn)
def _bosque(m):
    T = [t[0].nodes for t in m._predictors]
    return dict(base=float(np.ravel(m._baseline_prediction)[0]), f=[t['feature_idx'].tolist() for t in T], u=[t['num_threshold'].tolist() for t in T],
                i=[t['left'].tolist() for t in T], d=[t['right'].tolist() for t in T], v=[t['value'].tolist() for t in T], h=[t['is_leaf'].astype(int).tolist() for t in T])


def _compila(b):
    if not b['f']: return dict(base=b['base'], r=np.zeros(0, int))
    o = np.cumsum([0] + [len(x) for x in b['f']])[:-1]; cat = lambda k, t: np.concatenate([np.asarray(x, t) for x in b[k]])
    return dict(base=b['base'], r=o, f=cat('f', np.int64), u=cat('u', float), v=cat('v', float), h=cat('h', bool),
                i=np.concatenate([np.asarray(x, np.int64) + q for x, q in zip(b['i'], o)]), d=np.concatenate([np.asarray(x, np.int64) + q for x, q in zip(b['d'], o)]))


def _evalua(c, X):
    """Suma de todos los árboles en cada fila de X."""
    if not len(c['r']): return np.full(len(X), c['base'])
    out = np.full(len(X), c['base']); fila = np.arange(len(X))[:, None]
    for a in range(0, len(c['r']), 64):
        k = np.tile(c['r'][a:a + 64], (len(X), 1))
        while True:
            h = c['h'][k]
            if h.all(): break
            k = np.where(h, k, np.where(X[fila, c['f'][k]] <= c['u'][k], c['i'][k], c['d'][k]))
        out += c['v'][k].sum(1)
    return out


class Politica:
    """referencia, regla (uno o dos rasgos), aprendida (árboles potenciados) o mixta (un rasgo y, a igualdad, lo aprendido). Se guarda en JSON:
    Politica(**json.loads(json.dumps(p.d))).

    Para cuando se puede parar y (clave, sorteo del caso) >= (umbral, sorteo), comparados en orden lexicográfico. La clave son los rasgos de 'claves',
    con su signo, seguidos, si hay modelo, de su puntuación: coste previsto de seguir c(x) / probabilidad prevista de fallo al parar p(x)."""
    def __init__(s, **d): s.d, s._c = d, None
    def puntos(s, X):
        if s._c is None: s._c = (_compila(s.d['p']) if s.d['p'] else None, _compila(s.d['c']))
        p = 1 / (1 + np.exp(-_evalua(s._c[0], X))) if s._c[0] else np.full(len(X), s.d['p0']); return _evalua(s._c[1], X) / np.maximum(p, 1e-12)
    def quiere(s, nodo):
        d = s.d; k = tuple(g * nodo.x[j] for j, g in d['claves']) + ((float(s.puntos(np.array([nodo.x]))[0]),) if 'c' in d else ())
        return k + (nodo.z,) >= tuple(d['umbral']) + (d['sorteo'],)
    def decide(s, nodo):
        d = s.d; disp = [a for a, _ in nodo.acc]
        if not disp or d['tipo'] != 'referencia' and nodo.para and s.quiere(nodo): return None
        return d['accion'] if d.get('accion') in disp else disp[0]
    def corre(s, ad, nodo, conoce=True):
        while True:
            a = s.decide(nodo)
            if a is None: return nodo
            nodo = nodo.hijo(ad, a, conoce)
    def texto(s):
        d = s.d
        if d['tipo'] == 'referencia': return 'referencia'
        q = [f"{'+' if g > 0 else '-'}rasgo {j} >= {u:.6g}" for (j, g), u in zip(d['claves'], d['umbral'])] + ([f"puntuación aprendida >= {d['umbral'][-1]:.4g}"] if 'c' in d else [])
        return f"{d['tipo']}, acción {d['accion']}, " + ' y luego '.join(q) + f", sorteo {d['sorteo']:.3f}"


REFERENCIA = Politica(tipo='referencia')


def mide(ad, pol, raices_):
    f = [pol.corre(ad, r) for r in raices_]
    return np.array([n.g for n in f]), np.array([float(n.f > 0) for n in f]), np.array([n.u for n in f], float)


# ---------------------------------------------------------------- recorridos en matrices
class Caminos:
    """Para cada acción, el recorrido de cada caso repitiéndola hasta el final (si no está disponible, la habitual), en matrices [caso, paso].

    cam[None] es la referencia. Por acción: X rasgos, G coste acumulado, F fallo si se para (0/1), P se puede parar antes del final, L paso final, U unidades."""
    def __init__(s, ad=None, casos=(), semilla=0, **campos):
        if ad is None: s.__dict__.update(campos); return
        rng = random.Random(f'sorteo-{semilla}'); casos = list(casos); s.n = len(casos); s.z = np.array([rng.random() for _ in casos]); s.nombres = []; filas = {}
        def anda(r, a):
            n, L, d = r, [], False
            while True:
                for b, _ in n.acc:
                    if b not in s.nombres: s.nombres.append(b)
                L.append((n.x, n.g, float(n.f > 0), n.para and bool(n.acc), float(n.u)))
                if not n.acc: return L, d
                b = a if a in dict(n.acc) else n.acc[0][0]; d |= b != n.acc[0][0]; n = n.hijo(ad, b)
        while True:                                                  # una acción que aparece tarde obliga a otra pasada por los casos anteriores
            for i, c in enumerate(casos):
                falta = [a for a in [None] + s.nombres if filas.setdefault(a, [None] * s.n)[i] is None]
                if not falta: continue
                r = Nodo(ad, ad.inicio(c), 0, 0.0, True, s.z[i]); k = 0
                while k < len(falta):
                    filas.setdefault(falta[k], [None] * s.n)[i] = anda(r, falta[k]); k += 1
                    if k == len(falta): falta += [a for a in s.nombres if filas.setdefault(a, [None] * s.n)[i] is None]
            if all(x is not None for a in [None] + s.nombres for x in filas.setdefault(a, [None] * s.n)): break
        s.cam = {}
        for a in [None] + s.nombres:
            if a is not None and not any(d for _, d in filas[a]): s.cam[a] = s.cam[None]; continue      # nunca se aparta de la habitual: mismas matrices
            LL = [l for l, _ in filas[a]]; T = max(map(len, LL)); D = len(LL[0][0][0]); c = dict(X=np.zeros((s.n, T, D)), G=np.zeros((s.n, T)), F=np.zeros((s.n, T)), P=np.zeros((s.n, T), bool), U=np.zeros((s.n, T)), L=np.array([len(l) - 1 for l in LL]))
            for i, l in enumerate(LL):
                l = l + [l[-1][:3] + (False,) + l[-1][4:]] * (T - len(l))
                c['X'][i] = [q[0] for q in l]; c['G'][i] = [q[1] for q in l]; c['F'][i] = [q[2] for q in l]; c['P'][i] = [q[3] for q in l]; c['U'][i] = [q[4] for q in l]
            s.cam[a] = c
    def parte(s, idx):
        idx = np.asarray(idx); m = {}
        for a, c in s.cam.items():
            if id(c) not in m: m[id(c)] = {k: v[idx] for k, v in c.items() if k in 'XGFPUL'}
        return Caminos(n=len(idx), z=s.z[idx], nombres=s.nombres, cam={a: m[id(c)] for a, c in s.cam.items()})
    def distintos(s):
        """[(acciones que comparten recorrido, matrices)]."""
        o = {}
        for a in s.nombres: o.setdefault(id(s.cam[a]), ([], s.cam[a]))[0].append(a)
        return list(o.values())


def _rangos(c):
    """Posición de cada valor de cada rasgo entre los vistos (entero): conserva el orden y permite componer dos rasgos sin perder exactitud."""
    if 'R' not in c:
        n, T, D = c['X'].shape; c['R'] = np.empty((n, T, D), np.int64); c['m'] = []
        for j in range(D): u, inv = np.unique(c['X'][:, :, j], return_inverse=True); c['R'][:, :, j] = inv.reshape(n, T); c['m'].append(len(u))
    return c['R'], c['m']


def _clave(c, claves):
    """Entero que ordena los estados como la clave lexicográfica (rasgo, signo), (rasgo, signo)..."""
    R, m = _rangos(c); v = np.zeros(R.shape[:2], np.int64)
    for j, g in claves: v = v * m[j] + (R[:, :, j] if g > 0 else m[j] - 1 - R[:, :, j])
    return v


def _sucesos(V, c, z):
    """Al bajar el umbral desde +infinito, cada caso cambia de parada cuando el umbral alcanza un récord de su clave. V[n,T] entero >= 0.
    Devuelve los sucesos ordenados de umbral alto a bajo (clave y, a igualdad, sorteo): caso, paso, y cuánto cambian fallo, coste y unidades."""
    n, T = V.shape; L = c['L']; V = np.where(c['P'], V, -1); m = np.maximum.accumulate(V, 1)
    i, t = np.nonzero(V > np.concatenate([np.full((n, 1), -1, V.dtype), m[:, :-1]], 1)); sig = L[i].copy(); q = np.flatnonzero(i[1:] == i[:-1]); sig[q] = t[q + 1]
    v = V[i, t]; o = np.lexsort((-z[i], -v)); i, t, sig, v = i[o], t[o], sig[o], v[o]; w = z[i]
    return dict(i=i, t=t, v=v, z=w, fin=np.append((v[1:] != v[:-1]) | (w[1:] != w[:-1]), True)[:len(v)], dF=c['F'][i, t] - c['F'][i, sig], dG=c['G'][i, t] - c['G'][i, sig], dU=c['U'][i, t] - c['U'][i, sig])


def _prueba(suc, c, dentro, tope):
    """Orden fijo con los casos de 'dentro': se acepta un umbral solo si él y TODOS los más altos dejan los fallos en tope o menos.
    Devuelve cuántos sucesos de la lista completa quedan aceptados (0 = ninguno) o None si ni llegar al final pasa."""
    F0 = c['F'][np.arange(len(c['L'])), c['L']][dentro].sum()
    if tope < 0 or F0 > tope: return None
    cs = F0 + np.cumsum(np.where(dentro[suc['i']], suc['dF'], 0)); fin = np.flatnonzero(suc['fin']); malo = np.flatnonzero(cs[fin] > tope + 1e-9)
    g = malo[0] if len(malo) else len(fin); return 0 if g == 0 else int(fin[g - 1]) + 1


def _coste(suc, c, donde, e):
    """Coste y unidades totales, y fallos, de los casos de 'donde' con los e primeros sucesos aplicados."""
    k = np.arange(len(c['L'])); m = donde[suc['i'][:e]]; tot = lambda q, d: c[q][k, c['L']][donde].sum() + suc[d][:e][m].sum()
    return tot('G', 'dG'), tot('U', 'dU'), tot('F', 'dF')


def _para(pol, c, z):
    d = pol.d; X = c['X']; n, T, D = X.shape
    K = [g * X[:, :, j] for j, g in d['claves']]
    if 'c' in d: u, inv = np.unique(X.reshape(-1, D), axis=0, return_inverse=True); K.append(pol.puntos(u)[inv.ravel()].reshape(n, T))
    w = np.broadcast_to(z[:, None] >= d['sorteo'], (n, T))
    for k, u in zip(K[::-1], d['umbral'][::-1]): w = (k > u) | ((k == u) & w)
    return w & c['P']


def mide_caminos(pol, C):
    """Lo mismo que mide(), sobre las matrices: coste, fallo y unidades de cada caso."""
    d = pol.d; c = C.cam[None if d['tipo'] == 'referencia' else d['accion']]; i = np.arange(C.n); t = c['L']
    if d['tipo'] != 'referencia': w = _para(pol, c, C.z); t = np.where(w.any(1), w.argmax(1), c['L'])
    return c['G'][i, t], c['F'][i, t], c['U'][i, t]


# ---------------------------------------------------------------- parada óptima hacia atrás con árboles potenciados
def _entrena(c, lams, semilla=0, vueltas=(6, 3)):
    """Sobre un recorrido: p(x) = probabilidad de fallo si se para en x; para cada precio del fallo lam (de mayor a menor), c(x) = valor de seguir,
    ajustado hacia atrás: c(x) ~ coste del paso + mín(lam·p(x'), c(x')). Para c, si se repiten mucho, las filas con rasgos iguales se agrupan con su peso.
    Devuelve (bosque de p, p constante, [(lam, bosque de c, coste medio, fallos)] medidos en estos mismos casos)."""
    from sklearn.ensemble import HistGradientBoostingClassifier as HC, HistGradientBoostingRegressor as HR
    X, G, F, P, L = c['X'], c['G'], c['F'], c['P'], c['L']; n, T, D = X.shape; tt = np.arange(T)[None]; ter = tt == L[:, None]; sig = tt < L[:, None]; k = np.arange(n)
    U, inv = np.unique(X.reshape(-1, D), axis=0, return_inverse=True); inv = inv.reshape(n, T)
    y = F[P]; p0 = float((y.sum() + .5) / (len(y) + 1)); bp = None
    if 0 < y.sum() < len(y):
        mp = HC(max_iter=100, learning_rate=.06, max_leaf_nodes=8, min_samples_leaf=20, l2_regularization=5, early_stopping=False, random_state=semilla).fit(X[P], y)
        bp = _bosque(mp)
    pm = (1 / (1 + np.exp(-_evalua(_compila(bp), U))) if bp else np.full(len(U), p0))[inv]; dc = np.zeros((n, T)); dc[:, :-1] = G[:, 1:] - G[:, :-1]
    w = np.bincount(inv[sig], minlength=len(U)); usa = w > 0; out = []; V = None; agrupa = 2 * usa.sum() <= sig.sum(); HR_ = lambda: HR(max_iter=50, learning_rate=.12, max_leaf_nodes=8, min_samples_leaf=1 if agrupa else 20, l2_regularization=20 if agrupa else 0, early_stopping=False, random_state=semilla)
    for q, lam in enumerate(lams):
        SV = np.where(ter, lam * F, np.where(P, lam * pm, np.inf))
        if V is None:                              # valor de «parar en el primer punto permitido», como arranque
            V = SV.copy()
            for t in range(T - 2, -1, -1): V[:, t] = np.where(np.isinf(SV[:, t]), dc[:, t] + V[:, t + 1], SV[:, t])
        else: V = np.minimum(SV, V)
        C = None
        for _ in range(vueltas[q > 0] if usa.any() else 0):
            ob = np.zeros((n, T)); ob[:, :-1] = dc[:, :-1] + V[:, 1:]
            mc = HR_().fit(U[usa], (np.bincount(inv[sig], ob[sig], len(U)) / np.maximum(w, 1))[usa], sample_weight=w[usa]) if agrupa else HR_().fit(X[sig], ob[sig])
            bc = _bosque(mc); C = _evalua(_compila(bc), U)[inv]; V = np.where(ter, SV, np.where(P, np.minimum(SV, C), C))
        if C is None: bc = dict(base=0.0, f=[], u=[], i=[], d=[], v=[], h=[]); C = np.zeros((n, T))
        st = P & (lam * pm <= C); t = np.where(st.any(1), st.argmax(1), L); out.append((lam, bc, float(G[k, t].mean()), float(F[k, t].sum())))
    return bp, p0, out


# ---------------------------------------------------------------- aprender y certificar
def aprende(ad, casos, riesgo, delta=.05, semilla=0, propuesta=None, detalle=None, caminos=None, sorteo=True, escalones=('fijas', 'elegidas', 'aprendida')):
    """Devuelve la política más barata entre las certificadas; si no hay ninguna, la referencia.

    Garantía (APRENDER.md, teorema 2): si los casos son independientes y del mismo origen que los futuros, la probabilidad de devolver una política
    con riesgo real mayor que 'riesgo' es <= delta. propuesta: familias [(acción, rasgo, signo) o (acción, rasgo, signo, rasgo2, signo2)] escritas ANTES
    de ver los casos (también vale el atributo 'propuesta' del adaptador). caminos: recorridos ya calculados de esos mismos casos, en el mismo orden."""
    casos = list(casos); n = len(casos); C = caminos if caminos is not None else Caminos(ad, casos, semilla); z = C.z if sorteo else np.zeros(n); r = riesgo
    o = np.array(random.Random(f'reparto-{semilla}').sample(range(n), n), int); hay_u = any(c['U'].any() for c in C.cam.values())
    def merito(g, u, k): return g / max(u, 1e-12) if hay_u else g / max(k, 1)
    nota = (lambda **d: detalle.append(d)) if detalle is not None else (lambda **d: None)
    if getattr(ad, 'exacto', False):                # nada que probar: se para en cuanto puede_parar lo permite; se elige la acción con menos coste por unidad
        P = [Politica(tipo='regla', accion=a, claves=[], umbral=[], sorteo=0.0) for a in C.nombres] or [REFERENCIA]; m = []
        for p in P: g, _, u = mide_caminos(p, C); m.append(merito(g.sum(), u.sum(), n)); nota(escalon='exacto', politica=p.texto(), merito=m[-1])
        return P[int(np.argmin(m))]
    n1, n2 = int(PARTES[0] * n), int(PARTES[1] * n); todos = np.ones(n, bool); B = todos.copy(); B[o[:n1]] = False; S = todos.copy(); S[o[:n2]] = False; nS = int(S.sum()); D = C.cam[None]['X'].shape[2]
    g0 = C.cam[None]['G'][np.arange(n), C.cam[None]['L']]; cand = [(merito(g0[S].sum(), C.cam[None]['U'][np.arange(n), C.cam[None]['L']][S].sum(), nS), REFERENCIA)]
    nota(escalon='referencia', politica='referencia', merito=cand[0][0], _pol=REFERENCIA)
    def prueba(esc, a, cl, c, dentro, d, V=None, hace=None):
        """Prueba una sucesión con los casos de 'dentro' y margen d; si acepta algo, lo añade a los candidatos con su coste en S."""
        suc = _sucesos(_clave(c, cl) if V is None else V, c, z); tope = k_max(int(dentro.sum()), r, d); e = _prueba(suc, c, dentro, tope); p = None
        if e:
            i, t = suc['i'][e - 1], suc['t'][e - 1]; g, u, _ = _coste(suc, c, S, e)
            p = hace(i, t) if hace else Politica(tipo='regla', accion=a, claves=[[int(j), int(g_)] for j, g_ in cl], umbral=[float(g_ * c['X'][i, t, j]) for j, g_ in cl], sorteo=float(z[i])); cand.append((merito(g, u, nS), p))
        nota(escalon=esc, accion=a, claves=[list(map(int, x)) for x in cl], margen=d, casos=int(dentro.sum()), tope=tope, fallos=None if not e else float(_coste(suc, c, dentro, e)[2]), politica=p.texto() if p else None, merito=cand[-1][0] if p else None, _pol=p)
    # --- escalón 1: familias fijadas sin datos, con todos los casos
    prop = [tuple(q) for q in (propuesta if propuesta is not None else getattr(ad, 'propuesta', None) or [])]; d0 = delta * REPARTO['fijas']; K = len(C.nombres)
    for q in prop if 'fijas' in escalones else []: prueba('propuesta', q[0], [q[1:3]] + ([q[3:5]] if len(q) > 3 else []), C.cam[q[0]], todos, d0 / 2 / len(prop))
    for ka, a in enumerate(C.nombres if 'fijas' in escalones else []):
        for j in range(D):
            for g in (1, -1): prueba('fija', a, [(j, g)], C.cam[a], todos, d0 * (.5 if prop else 1) * ((ka == 0) * .5 + .5 / K) / (2 * D))
    # --- escalón 2: reglas de dos rasgos elegidas con los n1 primeros casos y probadas con el resto
    d1 = delta * REPARTO['elegidas']; k1 = k_max(n - n1, r, d1 / 2); kA = k1 * n1 / max(n - n1, 1); prom = []; z1 = z[o[:n1]]; uno = np.ones(n1, bool)
    def promesa(suc, c1):                           # coste que promete en los casos que eligen, con el tope de fallos que tendrá luego (interpolando entre enteros)
        m = []
        for k in (int(kA), int(kA) + 1): e = _prueba(suc, c1, uno, k if k1 >= 0 else -1) or 0; gg, uu, _ = _coste(suc, c1, uno, e); m.append(merito(gg, uu, n1))
        return m[0] + (kA - int(kA)) * (m[1] - m[0])
    for nombres, c in C.distintos() if n1 and 'elegidas' in escalones else []:
        c1 = {k: v[o[:n1]] for k, v in c.items() if k in 'XGFPUL'}; R, m = _rangos(c1)
        for j in range(D):
            for g in (1, -1):
                v = _clave(c1, [(j, g)]); sin_empates = len(np.unique(v[c1['P']])) == c1['P'].sum()
                for j2, g2 in [(None, 0)] + [(b, h) for b in range(D) if b != j for h in (1, -1)] * (not sin_empates):
                    cl = [(j, g)] + ([(j2, g2)] if j2 is not None else []); m = promesa(_sucesos(_clave(c1, cl), c1, z1), c1); prom += [(m, len(prom), a, cl, c) for a in nombres]
    prom.sort(key=lambda x: x[:2]); eleg = [x for x in prom if len(x[3]) == 1][:1]; eleg += [x for x in prom if eleg and len(x[3]) == 2 and x[0] < eleg[0][0]][:1]     # la mejor de un rasgo y, si promete más, la mejor de dos
    for _, _, a, cl, c in eleg: prueba('elegida', a, cl, c, B, d1 / len(eleg))
    # --- escalón 3: política aprendida con los n2 primeros casos y probada con el resto
    mixta = [x for x in eleg[:1] if 'aprendida' in escalones]; d2 = delta * REPARTO['aprendida']; k2 = k_max(nS, r, d2 / 2); mejor = None
    if n2 >= 40 and k2 >= 0 and 'aprendida' in escalones:
        cref = float(g0[o[:n2]].mean()); lams = [max(cref, 1e-9) / r * 10 ** x for x in np.linspace(.6, -2.4, 10)]
        for nombres, c in C.distintos()[:3]:
            c2 = {k: v[o[:n2]] for k, v in c.items() if k in 'XGFPUL'}; bp, p0, M = _entrena(c2, lams, semilla); ok = [q for q, m in enumerate(M) if m[3] <= k2 * n2 / nS]; q = ok[-1] if ok else 0
            if mejor is None or M[q][2] < mejor[0]: mejor = (M[q][2], nombres, c, bp, p0, M[q])      # el precio del fallo más barato que, en estos mismos casos, respeta el tope que tendrá luego
        _, nombres, c, bp, p0, (lam, bc, _, _) = mejor; nn, T, _ = c['X'].shape; U, inv = np.unique(c['X'].reshape(-1, D), axis=0, return_inverse=True); inv = inv.ravel(); a = nombres[0]
        mod = dict(p=bp, p0=p0, c=bc, lam=float(lam)); sc = Politica(tipo='aprendida', **mod).puntos(U); us, rs = np.unique(sc, return_inverse=True); sc = sc[inv].reshape(nn, T); rs = rs.ravel()[inv].reshape(nn, T)
        mixta = [x for x in mixta if x[4] is c]                    # la mejor regla de un rasgo, deshaciendo sus empates con lo aprendido
        prueba('aprendida', a, [], c, S, d2 / (1 + len(mixta)), rs, lambda i, t: Politica(tipo='aprendida', accion=a, claves=[], umbral=[float(sc[i, t])], sorteo=float(z[i]), **mod))
        for _, _, am, cl, _ in mixta: prueba('mixta', am, cl, c, S, d2 / 2, _clave(c, cl) * len(us) + rs, lambda i, t: Politica(tipo='mixta', accion=am, claves=[[int(j), int(g_)] for j, g_ in cl], umbral=[float(g_ * c['X'][i, t, j]) for j, g_ in cl] + [float(sc[i, t])], sorteo=float(z[i]), **mod))
    return min(cand, key=lambda x: x[0])[1]


# ---------------------------------------------------------------- suelo certificado de coste
def _kl(p, q):
    q = min(max(q, 1e-15), 1 - 1e-15); return (p * math.log(p / q) if p > 0 else 0.0) + ((1 - p) * math.log((1 - p) / (1 - q)) if p < 1 else 0.0)
def _abajo(p, x):                                  # menor q <= p con kl(p,q) <= x
    lo, hi = 0.0, p
    for _ in range(60): m = (lo + hi) / 2; lo, hi = (lo, m) if _kl(p, m) <= x else (m, hi)
    return lo
def _arriba(a, x):                                 # mayor p >= a con kl(p,a) <= x
    lo, hi = a, 1.0
    for _ in range(60): m = (lo + hi) / 2; lo, hi = (m, hi) if _kl(m, a) <= x else (lo, m)
    return hi


def _oraculo(ad, caso, tope):
    """Recorre TODAS las sucesiones de acciones del caso, podando lo que ya cuesta más que la mejor parada sin fallo. Devuelve (coste mínimo
    de parar sin fallo, coste mínimo de parar, si lo recorrió entero)."""
    b0 = b1 = math.inf; pila = [(ad.inicio(caso), 0.0)]; vistos = 0
    while pila:
        e, g = pila.pop()
        if g >= b0: continue
        vistos += 1
        if vistos > tope: return b0, b1, False
        acc = ad.acciones(e)
        if not acc or ad.puede_parar(e):
            b1 = min(b1, g)
            if not ad.fallo(e) > 0: b0 = g; continue
        pila += [(ad.aplica(e, a), g + c) for a, c in reversed(acc)]
    return b0, b1, True


def _historias(c, lam, M):
    """Mínimo, entre las políticas que deciden parar mirando solo la historia de rasgos del recorrido, de la suma de mín(coste, M) + lam·fallo."""
    X, G, F, P, L = c['X'], np.minimum(c['G'], M), c['F'], c['P'], c['L']; n, T, D = X.shape; S = np.zeros((n, T), np.int64); ant = np.zeros(n, np.int64)
    for t in range(T): ant = np.unique(np.column_stack([ant, X[:, t], P[:, t], L == t]), axis=0, return_inverse=True)[1].ravel(); S[:, t] = ant
    V = None; lam = np.asarray(lam, float)
    for t in range(T - 1, -1, -1):
        i = np.flatnonzero(L >= t); s = S[i, t]; k = s.max() + 1; para = np.zeros((k, len(lam))); np.add.at(para, s, G[i, t, None] + F[i, t, None] * lam)
        fin = np.zeros(k, bool); fin[S[L == t, t]] = True; pp = np.zeros(k, bool); pp[S[i, t][P[i, t]]] = True; v = para
        if V is not None:
            j = np.flatnonzero(L > t); pad = np.full(len(V), -1); pad[S[j, t + 1]] = S[j, t]; sigue = np.zeros((k, len(lam))); np.add.at(sigue, pad[pad >= 0], V[pad >= 0])
            v = np.where(fin[:, None], para, np.where(pp[:, None], np.minimum(para, sigue), sigue))
        V = v
    return V.sum(0)


def techo(ad, casos, riesgo, delta=.05, clase='oraculo', M=None, caminos=None, semilla=0, aparta=.2, tope=4000):
    """Suelo de coste medio por caso de CUALQUIER política de una clase con riesgo real <= riesgo, sin entrenar ninguna.

    clase 'oraculo': todas las políticas (conocen hasta el desenlace); recorre todas las sucesiones de acciones de cada caso, hasta 'tope' estados.
    clase 'rasgos': las que repiten una acción y deciden parar mirando solo los rasgos vistos por el camino (toda regla y la política aprendida).
    Con probabilidad >= 1-delta el coste real de toda política de la clase con riesgo <= riesgo es >= suelo_certificado (APRENDER.md, teorema 3).
    M (tope de coste por caso) debe fijarse sin mirar los casos que certifican: si no se da, lo fija el primer 'aparta' de los casos y certifica el resto."""
    casos = list(casos); n = len(casos); o = random.Random(f'reparto-{semilla}').sample(range(n), n); a = riesgo
    if clase == 'oraculo':
        R = [_oraculo(ad, c, tope) for c in casos]; entero = all(x[2] for x in R); g0 = np.array([x[0] for x in R]); g1 = np.array([x[1] for x in R]); cref = float(np.mean(g0[np.isfinite(g0)]))
        medio = lambda i, lam, M: np.array([np.minimum(np.minimum(g0[i], M), np.minimum(g1[i], M) + l).sum() for l in lam])
    else:
        C = caminos if caminos is not None else Caminos(ad, casos, semilla); entero = True; cref = float(C.cam[None]['G'][np.arange(n), C.cam[None]['L']].mean())
        medio = lambda i, lam, M: np.min([_historias({k: v[i] for k, v in c.items() if k in 'XGFPUL'}, lam, M) for _, c in C.distintos()], 0)
    lam = np.r_[0, max(cref, 1e-9) / a * np.geomspace(1e-4, 1e2, 70)]; i0 = np.array(o[:int(aparta * n)] if M is None else [], int); i1 = np.array(o[len(i0):], int); n1 = len(i1)
    if M is None: M = 3 * float(max(0, (medio(i0, lam, math.inf) / max(len(i0), 1) - lam * a).max()))
    x = math.log(2 / delta) / n1; est = float(max(0, (medio(i1, lam, math.inf) / n1 - lam * a).max())); Lm = medio(i1, lam, M) / n1; ch = float(max(0, (Lm - lam * _arriba(a, x)).max()))
    return dict(clase=clase, casos=n1, M=M, suelo_estimado=est, suelo_certificado=M * _abajo(min(1.0, ch / M), x) if M > 0 else 0.0, confianza=1 - delta, recorrido_entero=entero,
                vale_para='toda política' if clase == 'oraculo' and entero else 'políticas dentro de los estados recorridos' if clase == 'oraculo' else 'políticas que repiten una acción y paran mirando solo los rasgos')
