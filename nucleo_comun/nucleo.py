"""Núcleo común: decide qué consultar, cuándo parar y cuándo volver a la referencia. No conoce ninguna aplicación.

Una aplicación se conecta escribiendo un Adaptador. El núcleo aprende con casos ya resueltos (aprende), elige la política
más barata que supera una prueba de riesgo en casos que no usó para aprender y la aplica con auditoría (Ejecutor)."""
import json, math, random
import numpy as np


class Adaptador:
    """Contrato. Los estados son de la aplicación: el núcleo no mira dentro."""
    nombre = '?'
    exacto = False                                # True: solo se puede parar cuando el resultado ya es seguro
    def inicio(self, caso): raise NotImplementedError             # estado sin haber consultado nada
    def acciones(self, estado): raise NotImplementedError         # [(nombre, coste)]; [] si no queda nada; la primera es la habitual
    def aplica(self, estado, accion): raise NotImplementedError   # estado NUEVO tras consultar; no cambia el anterior
    def rasgos(self, estado): raise NotImplementedError           # tupla de números que resumen lo conocido (siempre la misma longitud)
    def puede_parar(self, estado): return True
    def unidades(self, estado): return 0          # trabajo ya resuelto, si el caso es un tramo de un proceso continuo
    def fallo(self, estado): raise NotImplementedError            # 1 si parar aquí sería un error. Solo para aprender y auditar


class Nodo:
    __slots__ = ('e', 'x', 'acc', 'para', 'f', 'u', 'n', 'g', 'h', 'c')
    def __init__(s, ad, e, n, g, conoce=True):
        s.e, s.n, s.g, s.h, s.c = e, n, g, {}, None
        s.acc = ad.acciones(e); s.para = bool(ad.puede_parar(e)) or not s.acc
        s.x = tuple(map(float, ad.rasgos(e))) + (float(n), float(s.acc[0][1] if s.acc else 0))
        s.f = float(ad.fallo(e)) if conoce and s.para else 1.0; s.u = ad.unidades(e)
    def hijo(s, ad, a, conoce=True):
        if a not in s.h: s.h[a] = Nodo(ad, ad.aplica(s.e, a), s.n + 1, s.g + dict(s.acc)[a], conoce)
        return s.h[a]


def arbol(X, Y, hojas, minimo):
    """Árbol de regresión con varias salidas. Devuelve [(rasgo, corte, izquierda, derecha)] y rasgo -1 en las hojas (izquierda = celda)."""
    Y = (Y - Y.mean(0)) / (Y.std(0) + 1e-9); nodos = [None]; pend = []
    def mejor(i):
        b = (1e-9, None)
        if len(i) < 2 * minimo: return b
        y = Y[i]; tot = y.sum(0); base = (tot ** 2).sum() / len(i)
        for j in range(X.shape[1]):
            v = X[i, j]; q = np.unique(np.quantile(v, np.linspace(.03, .97, 24), method='lower')); q = q[q < v.max()]
            if not len(q): continue
            k = np.searchsorted(q, v); n = np.bincount(k, minlength=len(q) + 1)[:-1].cumsum()
            S = np.stack([np.bincount(k, y[:, o], len(q) + 1)[:-1].cumsum() for o in range(Y.shape[1])], 1)
            m = len(i) - n; g = np.where((n >= minimo) & (m >= minimo), (S ** 2).sum(1) / np.maximum(n, 1) + ((tot - S) ** 2).sum(1) / np.maximum(m, 1) - base, 0)
            if g.max() > b[0]: b = (g.max(), (j, float(q[g.argmax()])))
        return b
    pend.append((mejor(np.arange(len(X))), 0, np.arange(len(X)))); listas = 1
    while listas < hojas:
        p = max(range(len(pend)), key=lambda k: pend[k][0][0]); (g, c), t, i = pend[p]
        if c is None: break
        pend.pop(p); m = X[i, c[0]] <= c[1]; nodos[t] = (c[0], c[1], len(nodos), len(nodos) + 1)
        for k in (i[m], i[~m]): pend.append((mejor(k), len(nodos), k)); nodos.append(None)
        listas += 1
    for c, (_, t, _) in enumerate(pend): nodos[t] = (-1, 0.0, c, c)
    return nodos


def celda(nodos, x):
    t = 0
    while nodos[t][0] >= 0: t = nodos[t][2] if x[nodos[t][0]] <= nodos[t][1] else nodos[t][3]
    return nodos[t][2]


def cota(fallos, n, delta):
    """Límite superior exacto (Clopper-Pearson) del riesgo."""
    if fallos >= n: return 1.0
    lo, hi = fallos / n, 1.0
    for _ in range(50):
        p = (lo + hi) / 2; t = s = (1 - p) ** n if p < 1 else 0.0
        for k in range(fallos): t *= (n - k) / (k + 1) * p / (1 - p); s += t
        lo, hi = (p, hi) if s > delta else (lo, p)
    return hi


class Politica:
    """Tabla (celda -> valor de parar y de cada acción), regla de un rasgo o referencia. Se guarda en JSON."""
    def __init__(s, **d): s.d = d
    def decide(s, nodo):
        d = s.d; disp = [a for a, _ in nodo.acc]
        if not disp: return None
        if d['tipo'] == 'tabla':
            q = d['q'][(0 if nodo.para else d['corte']) + celda(d['arboles'][0 if nodo.para else 1], nodo.x)]
            op = [(q[1 + d['nombres'].index(a)], a) for a in disp if a in d['nombres']] or [(0.0, disp[0])]
            m = min(op, key=lambda o: o[0]); return None if nodo.para and q[0] <= m[0] else m[1]
        if d['tipo'] == 'regla' and nodo.para and d['signo'] * nodo.x[d['rasgo']] >= d['umbral']: return None
        return d['accion'] if d.get('accion') in disp else disp[0]
    def corre(s, ad, raiz, conoce=True):
        while True:
            a = s.decide(raiz)
            if a is None: return raiz
            raiz = raiz.hijo(ad, a, conoce)


REFERENCIA = Politica(tipo='referencia')


class Aprendiz:
    def __init__(s, ad, casos, semilla=0, hojas=160, minimo=25):
        s.ad, s.rng, s.hojas, s.minimo = ad, random.Random(semilla), hojas, minimo
        s.raices = [Nodo(ad, ad.inicio(c), 0, 0.0) for c in casos]; s.nombres = []; s.vistos = {}
        fin = [REFERENCIA.corre(ad, r) for r in s.raices]; s.cref = float(np.mean([f.g for f in fin])); s.uref = float(np.mean([f.u for f in fin]))
        for r in s.raices:
            s.anota(r, REFERENCIA)
            for _ in range(2): s.anota(r, None)
        s.precios = [] if ad.exacto else [s.cref * 10 ** e for e in np.linspace(-1.3, 3.2, 28)]
        s.q = None
        for ronda in range(3): s.ajusta()

    def anota(s, nodo, pol, azar=1.0):
        """Recorre un caso y guarda los nodos por los que pasa, con todas sus continuaciones de un paso."""
        while nodo.acc:
            if id(nodo) not in s.vistos: s.vistos[id(nodo)] = nodo
            for a, _ in nodo.acc:
                if a not in s.nombres: s.nombres.append(a)
                nodo.hijo(s.ad, a)
            a = pol.decide(nodo) if pol and s.rng.random() < azar else s.rng.choice(nodo.acc)[0]
            if a is None: break
            nodo = nodo.h[a]

    def ajusta(s):
        N = list(s.vistos.values()); K = len(s.nombres); X = np.array([n.x for n in N]); P = np.array([n.para for n in N]); F = np.array([n.f for n in N])
        gr = [np.flatnonzero(P), np.flatnonzero(~P)]; act = np.array([[dict(n.acc).get(a, np.nan) for a in s.nombres] for n in N])
        s.du = np.array([[n.h[a].u - n.u if a in n.h else 0 for a in s.nombres] for n in N], float); s.ff = np.array([[n.h[a].f if a in n.h else 0 for a in s.nombres] for n in N])
        if s.q is None: Y = np.column_stack([F, s.ff, act - s.du * s.cref / max(s.uref, 1)])
        else:
            tres = s.q[::max(1, len(s.q) // 3)][:3]; cel = [[s.donde(n.h[a]) if a in n.h and n.h[a].acc else -1 for a in s.nombres] for n in N]
            cel = np.array(cel).reshape(len(N), K); Y = [F]
            for lam, rho, q in tres: Y += [act - rho * s.du + np.where(cel >= 0, q.min(1)[cel], lam * s.ff)]
            Y = np.column_stack(Y)
        med = np.nanmean(np.where(np.isfinite(Y), Y, np.nan), 0); Y = np.where(np.isfinite(Y), Y, med)
        s.arb = [arbol(X[g], Y[g], s.hojas, s.minimo) if len(g) else [(-1, 0.0, 0, 0)] for g in gr]
        s.corte = sum(n[0] < 0 for n in s.arb[0]); C = s.corte + sum(n[0] < 0 for n in s.arb[1])
        for n in N:
            n.c = None
            for h in n.h.values(): h.c = None
        c0 = np.array([s.donde(n) for n in N]); cnt = np.bincount(c0, minlength=C); pf = (np.bincount(c0, F, C) + .5) / (cnt + 1); pf[s.corte:] = np.inf
        T = np.zeros((K, C, C)); r = np.full((C, K), np.nan); u = np.zeros((C, K)); z = np.zeros((C, K))
        for k, a in enumerate(s.nombres):
            i = np.flatnonzero(~np.isnan(act[:, k])); m = np.bincount(c0[i], minlength=C); ok = np.maximum(m, 1)
            sig = np.array([s.donde(N[j].h[a]) if N[j].h[a].acc else -1 for j in i]); v = sig >= 0
            np.add.at(T[k], (c0[i][v], sig[v]), 1); T[k] /= ok[:, None]; u[:, k] = np.bincount(c0[i], s.du[i, k], C) / ok
            z[:, k] = np.bincount(c0[i], np.where(v, 0, s.ff[i, k]), C) / ok; r[:, k] = np.where(m >= 8, np.bincount(c0[i], act[i, k], C) / ok, np.nan)
        ini = np.array([s.donde(x) for x in s.raices]); r = np.where(np.isnan(r), 1e9, r)
        def resuelve(lam, rho):
            V = np.zeros(C); q = np.zeros((C, K + 1)); q[:, 0] = lam * pf if lam else np.where(np.isinf(pf), np.inf, 0 if not s.ad.exacto else np.inf)
            for _ in range(600):
                with np.errstate(all='ignore'): q[:, 1:] = r - rho * u + lam * z + (T @ V).T   # avisos falsos de Accelerate en Mac
                W = q.min(1); assert not np.isnan(W).any()
                if np.abs(W - V).max() < 1e-7 * (s.cref + 1): break
                V = np.minimum(W, 1e8)
            return q, V[ini].mean()
        s.q = []
        for lam in s.precios or [0.0]:
            lo, hi = 0.0, (s.cref / s.uref * 1.5 if s.uref else 0.0)
            for _ in range(14 if s.uref else 0):
                rho = (lo + hi) / 2; lo, hi = (rho, hi) if resuelve(lam, rho)[1] > 0 else (lo, rho)
            s.q.append((lam, lo, resuelve(lam, lo)[0]))
        for lam, _, q in s.q[::max(1, len(s.q) // 4)]:
            for x in s.raices: s.anota(x, s.tabla(q), .9)

    def donde(s, n):
        if n.c is None: n.c = (0 if n.para else s.corte) + celda(s.arb[0 if n.para else 1], n.x)
        return n.c
    def tabla(s, q): return Politica(tipo='tabla', arboles=s.arb, corte=s.corte, nombres=s.nombres, q=np.minimum(q, 1e12).tolist())

    def familias(s):
        """Familias de políticas, cada una de la más segura a la más barata: la tabla aprendida y reglas sencillas de un solo rasgo."""
        tabla = [s.tabla(q) for _, _, q in s.q[::-1]]
        if s.ad.exacto: return tabla, [[REFERENCIA]] + [[Politica(tipo='regla', rasgo=0, signo=0, umbral=1, accion=a)] for a in s.nombres]
        X = np.array([n.x for n in s.vistos.values()]); cortes = [np.unique(np.quantile(X[:, j], np.linspace(0, 1, 50), method='nearest')) for j in range(X.shape[1])]
        return tabla, [[Politica(tipo='regla', rasgo=j, signo=g, umbral=float(u), accion=a) for u in sorted(g * cortes[j], reverse=True)] for j in range(X.shape[1]) for g in (1, -1) for a in s.nombres]


def mide_reglas(ad, reglas, raices):
    """Lo mismo que mide() para muchas reglas de un rasgo, recorriendo cada caso una sola vez por acción."""
    out = []; caminos = {}
    for p in reglas:
        a = p.d['accion']
        if a not in caminos:
            L = []
            for n in raices:
                c = [n]
                while n.acc: n = n.hijo(ad, a if a in dict(n.acc) else n.acc[0][0]); c.append(n)
                L.append(c)
            T = max(map(len, L)); caminos[a] = [np.array([[f(c[min(t, len(c) - 1)]) for t in range(T)] for c in L]) for f in (lambda n: n.x, lambda n: n.g, lambda n: n.f, lambda n: n.para, lambda n: not n.acc, lambda n: n.u)]
        X, G, F, P, Z, U = caminos[a]; t = ((P & (p.d['signo'] * X[:, :, p.d['rasgo']] >= p.d['umbral'])) | Z).argmax(1); i = np.arange(len(t)); out.append((G[i, t], F[i, t], U[i, t]))
    return out


def mide(ad, pol, raices):
    f = [pol.corre(ad, r) for r in raices]
    return np.array([n.g for n in f]), np.array([n.f for n in f]), np.array([n.u for n in f], float)


def aprende(ad, casos, riesgo, delta=.05, semilla=0, detalle=None):
    """Aprende con el 55 % de los casos y prueba el riesgo en el resto. Devuelve la política más barata entre las que lo cumplen.

    Prueban su riesgo tres familias: la tabla aprendida y las dos reglas sencillas más prometedoras. Cada una se recorre de la más
    segura a la más barata y se para en el primer suspenso, con delta/3. Así, la probabilidad de aceptar una que incumple es <= delta."""
    casos = list(casos); random.Random(semilla).shuffle(casos); k = int((.7 if ad.exacto else .55) * len(casos))
    ap = Aprendiz(ad, casos[:k], semilla); S = [Nodo(ad, ad.inicio(c), 0, 0.0) for c in casos[k:]]; tabla, simples = ap.familias()
    if ad.exacto:
        def precio(p): g, _, u = mide(ad, p, S); return g.sum() / max(u.sum(), 1)
        return min(tabla + [f[0] for f in simples], key=precio)
    def promesa(fam):                             # coste al que llegaría en los casos de aprendizaje
        m = ap.cref
        for g, f, _ in mide_reglas(ad, fam, ap.raices):
            if (f.sum() + .5) / (len(f) + 1) > riesgo: break
            m = min(m, g.mean())
        return m
    mejor = (mide(ad, REFERENCIA, S)[0].mean(), REFERENCIA)
    for fam in [tabla] + sorted(simples, key=promesa)[:2]:
        for p in fam:
            g, f, _ = mide(ad, p, S); c = cota(int(f.sum()), len(f), delta / 3)
            if detalle is not None: detalle.append((p.d['tipo'], p.d.get('rasgo', -1), p.d.get('signo', 0), p.d.get('umbral', 0), f.mean(), g.mean(), c))
            if c > riesgo: break
            if g.mean() < mejor[0]: mejor = (g.mean(), p)
    return mejor[1]


class Ejecutor:
    """Aplica la política en producción. Audita una parte de los casos llegando a la referencia; si el riesgo prometido deja de cumplirse, vuelve a ella."""
    def __init__(s, ad, pol, riesgo, auditoria=.05, alarma=.05, semilla=0, registro=None):
        s.ad, s.pol, s.riesgo, s.aud, s.rng, s.reg = ad, pol, riesgo, auditoria, random.Random(semilla), registro
        s.tope, s.apuestas, s.e, s.alarma = 1 / alarma, [k / riesgo for k in (.1, .2, .4, .7)], [1.0] * 4, False
    def caso(s, caso):
        n = (REFERENCIA if s.alarma else s.pol).corre(s.ad, Nodo(s.ad, s.ad.inicio(caso), 0, 0.0, False), False); g = n.g; aud = False
        if not s.alarma and s.rng.random() < s.aud:
            aud = True; fallo = float(s.ad.fallo(n.e)); g = REFERENCIA.corre(s.ad, n, False).g
            s.e = [e * (1 + b * (fallo - s.riesgo)) for e, b in zip(s.e, s.apuestas)]; s.alarma = sum(s.e) / 4 >= s.tope
        if s.reg: s.reg.write(json.dumps(dict(caso=str(caso), pasos=n.n, coste=g, auditado=aud, alarma=s.alarma)) + '\n')
        return n, g
