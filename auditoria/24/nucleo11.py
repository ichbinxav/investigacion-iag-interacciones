"""Núcleo común 1.1 (propuesta de la auditoría 24). Se monta SOBRE nucleo.py congelado, que no se modifica: usa el mismo contrato y los mismos adaptadores.

Cambios: cota en logaritmos; `exacto` respeta puede_parar; sin celdas antiguas; reglas de un rasgo probadas con todos los casos
(procedimiento P* de investigacion/nucleo_menosdatos); reglas de dos rasgos aprendidas en A y probadas en S; detector que no se
agota (investigacion/nucleo_alarma), auditoría que para cuando el veredicto es seguro y estado que sobrevive a un reinicio."""
import math, random
import numpy as np
import nucleo as N


def k_max(n, r, d):
    """Mayor k con P(Bin(n,r) <= k) <= d; -1 si no hay ninguno. En logaritmos: no se desborda."""
    if d <= 0: return -1
    ac, l, lr = -math.inf, n * math.log1p(-r), math.log(r) - math.log1p(-r)
    for k in range(n + 1):
        ac = max(ac, l) + math.log1p(math.exp(-abs(ac - l))) if ac > -math.inf else l
        if ac > math.log(d): return k - 1
        l += math.log((n - k) / (k + 1)) + lr if k < n else 0
    return n


class Nodo(N.Nodo):
    """Con exacto=True, si ya se puede parar no quedan acciones: así puede_parar cuenta de verdad."""
    __slots__ = ()
    def __init__(s, ad, e, n, g, conoce=True):
        super().__init__(ad, e, n, g, conoce)
        if ad.exacto and s.para: s.acc = []; s.x = s.x[:-1] + (0.0,)
        if conoce and s.f not in (0.0, 1.0): raise ValueError('fallo() debe devolver 0 o 1')
        if any(c < 0 or c != c for _, c in s.acc) or any(v != v for v in s.x): raise ValueError('costes negativos o rasgos NaN')
    def hijo(s, ad, a, conoce=True):
        if a not in s.h: s.h[a] = Nodo(ad, ad.aplica(s.e, a), s.n + 1, s.g + dict(s.acc)[a], conoce)
        return s.h[a]


class Politica(N.Politica):
    def decide(s, nodo):
        d = s.d
        if d['tipo'] != 'regla2': return super().decide(nodo)
        disp = [a for a, _ in nodo.acc]
        if not disp: return None
        u = d['umbral'] if nodo.x[d['rasgo2']] <= d['corte'] else d['umbral2']
        if nodo.para and d['signo'] * nodo.x[d['rasgo']] >= u: return None
        return d['accion'] if d['accion'] in disp else disp[0]


class Aprendiz(N.Aprendiz):
    """El de la versión 1, pero recibe los nodos ya hechos y borra también la celda guardada de las raíces."""
    def __init__(s, ad, raices, semilla=0, hojas=160, minimo=25):
        s.ad, s.rng, s.hojas, s.minimo, s.raices, s.nombres, s.vistos = ad, random.Random(semilla), hojas, minimo, raices, [], {}
        fin = [N.REFERENCIA.corre(ad, r) for r in raices]; s.cref = float(np.mean([f.g for f in fin])); s.uref = float(np.mean([f.u for f in fin]))
        for r in raices:
            s.anota(r, N.REFERENCIA)
            for _ in range(2): s.anota(r, None)
        s.precios = [] if ad.exacto else [s.cref * 10 ** e for e in np.linspace(-1.3, 3.2, 28)]; s.q = None
        for _ in range(3): s.ajusta()
    def ajusta(s):
        for r in s.raices: r.c = None
        super().ajusta()


class Caminos:
    """Todos los estados de repetir una acción hasta el final, en matrices [caso, paso]."""
    def __init__(s, ad, a, raices):
        L = []
        for n in raices:
            c = [n]
            while n.acc: n = n.hijo(ad, a if a in dict(n.acc) else n.acc[0][0]); c.append(n)
            L.append(c)
        T = max(map(len, L)); m = lambda f, t=float: np.array([[f(c[min(k, len(c) - 1)]) for k in range(T)] for c in L], t)
        s.X, s.G, s.F, s.P = m(lambda n: n.x), m(lambda n: n.g), m(lambda n: n.f), m(lambda n: n.para and bool(n.acc), bool)
    def valores(s, j, g): return np.where(s.P, g * s.X[:, :, j], -np.inf)
    def fin(s, V, u, I): W = V[I] >= u; t = np.where(W.any(1), W.argmax(1), V.shape[1] - 1); return s.G[I, t], s.F[I, t]


def umbral(V, F, tope):
    """Menor u tal que en todos los u' >= u los fallos no pasan de tope (teorema 1 de nucleo_menosdatos). inf = referencia."""
    if tope < 0: return math.inf
    m = np.maximum.accumulate(V, 1); n, T = V.shape; rec = V > np.concatenate([np.full((n, 1), -np.inf), m[:, :-1]], 1)
    i, t = np.nonzero(rec)
    if not len(i): return math.inf
    sig = np.full(len(i), T - 1); mis = np.flatnonzero(i[1:] == i[:-1]); sig[mis] = t[mis + 1]
    o = np.argsort(-V[i, t], kind='stable'); v = V[i, t][o]; d = (F[i, t] - F[i, sig])[o]
    fin = np.append(v[1:] != v[:-1], True); c = np.cumsum(d)[fin]; w = v[fin]; malo = np.flatnonzero(c > tope + 1e-9)
    j = malo[0] if len(malo) else len(w); return float(w[j - 1]) if j else math.inf


def dos_rasgos(C, a, A, precios, riesgo, cuantos=3, U=12):
    """Con los casos A: para cada precio del fallo, la mejor regla «umbral u1 si rasgo2 <= corte y u2 si no». De segura a barata."""
    G, F = C.G[A], C.F[A]; n, T = G.shape; ii = np.arange(n)[:, None]; mejor = [(np.inf, None)] * len(precios); R = C.X.shape[2]; ran = []
    for j in range(R):
        for g in (1, -1):
            V = C.valores(j, g); f = V[np.isfinite(V)]
            if not len(f) or f.min() == f.max(): continue
            u = umbral(V[A], F, int(riesgo * n)); c = C.fin(V, u, A)[0].mean(); ran.append((c, j, g))
    for _, j, g in sorted(ran)[:cuantos]:
        V = C.valores(j, g)[A]; f = V[np.isfinite(V)]; us = np.unique(np.quantile(f, np.linspace(0, 1, U), method='nearest')); us = np.append(us, np.inf)
        val = np.unique(f)
        if len(val) <= U: us = np.append(val, np.inf)
        for k in range(R):
            Z = C.X[A][:, :, k]; z = Z[C.P[A]]; cs = np.unique(np.quantile(z, np.linspace(0, .9, 7), method='nearest')); cs = cs[cs < z.max()]
            for c in cs:
                dentro = Z <= c
                def primero(M): Y = np.where(M, V, -np.inf)[:, :, None] >= np.where(np.isinf(us), 1e300, us); return np.where(Y.any(1), Y.argmax(1), T - 1)
                T1, T2 = primero(dentro), primero(~dentro); t = np.minimum(T1[:, :, None], T2[:, None, :]).reshape(n, -1)
                co, fa = G[ii, t].mean(0), F[ii, t].mean(0)
                for q, lam in enumerate(precios):
                    J = co + lam * fa; m = int(J.argmin())
                    if J[m] < mejor[q][0]: mejor[q] = (J[m], dict(tipo='regla2', rasgo=j, signo=g, rasgo2=k, corte=float(c), umbral=float(min(us[m // len(us)], 1e300)), umbral2=float(min(us[m % len(us)], 1e300)), accion=a))
    sal = []
    for _, d in mejor[::-1]:
        if d and d not in sal: sal.append(d)
    return [Politica(**d) for d in sal]


class Taller:
    """Lo caro, una sola vez: aprende con el 55 % (A) y prepara las sucesiones de políticas. elige() hace las pruebas de riesgo."""
    def __init__(s, ad, casos, riesgo, semilla=0, dos=True):
        casos = list(casos); random.Random(semilla).shuffle(casos); n = len(casos); k = int(.55 * n); Z = raices(ad, casos)
        s.ad, s.r, s.n, s.k, s.S = ad, riesgo, n, k, Z[k:]; ap = s.ap = Aprendiz(ad, Z[:k], semilla); s.cam = {a: Caminos(ad, a, Z) for a in ap.nombres}
        pr = [ap.cref * 10 ** e for e in np.linspace(-1, 3.2, 40)]; med = lambda L: [(p, *N.mide(ad, p, s.S)[:2]) for p in L]
        s.tabla = med([Politica(**p.d) for p in ap.familias()[0]]); s.dos = [med(dos_rasgos(s.cam[a], a, np.arange(k), pr, riesgo)) for a in ap.nombres] if dos else []
    def elige(s, delta=.05, reparto=(.25, .25, .25, .25), propuesta=None, detalle=None):
        dt, d2, dp, dr = [x * delta for x in reparto]; IS = np.arange(s.k, s.n)
        if propuesta is None: dr += dp
        cand = [(N.mide(s.ad, N.REFERENCIA, s.S)[0].mean(), 'referencia', N.REFERENCIA)]
        fam = [(j, g, a) for a in s.ap.nombres for j in range(s.cam[a].X.shape[2]) for g in (1, -1)]; assert propuesta is None or propuesta in fam
        for j, g, a in fam:
            C = s.cam[a]; V = C.valores(j, g); es = (j, g, a) == propuesta; u = umbral(V, C.F, k_max(s.n, s.r, dp if es else dr / max(1, len(fam) - (propuesta is not None))))
            if u < math.inf: cand.append((C.fin(V, u, IS)[0].mean(), 'propuesta' if es else 'un rasgo', Politica(tipo='regla', rasgo=j, signo=g, umbral=u, accion=a)))
        for nom, L, d in [('tabla', s.tabla, dt)] + [('dos rasgos', L, d2 / len(s.dos)) for L in s.dos]:
            t = k_max(s.n - s.k, s.r, d)
            for p, g, f in L:
                if f.sum() > t: break
                cand.append((g.mean(), nom, p))
        if detalle is not None: detalle += cand
        return min(cand, key=lambda x: x[0])


def aprende(ad, casos, riesgo, delta=.05, semilla=0, reparto=(.25, .25, .25, .25)):
    """Reparte delta entre: tabla (probada en S), dos rasgos (en S), familia propuesta por el adaptador (todos los casos) y las demás de un rasgo (todos).

    ad.propuesta = (rasgo, signo, acción), escrita ANTES de ver datos; si falta, su parte pasa a las demás de un rasgo.
    A y S se fijan sin mirar los casos. Cada sucesión se recorre de segura a barata y se corta en el primer suspenso: P(aceptar una mala) <= delta."""
    if not ad.exacto: return Taller(ad, casos, riesgo, semilla).elige(delta, reparto, getattr(ad, 'propuesta', None))[2]
    casos = list(casos); random.Random(semilla).shuffle(casos)
    k = int(.7 * len(casos)); ap = Aprendiz(ad, raices(ad, casos[:k]), semilla); S = raices(ad, casos[k:]); tabla, simples = ap.familias()
    def precio(p): g, _, u = N.mide(ad, p, S); return g.sum() / max(u.sum(), 1)
    return min(tabla + [f[0] for f in simples], key=precio)


def raices(ad, casos): return [Nodo(ad, ad.inicio(c), 0, 0.0) for c in casos]


class Ejecutor:
    """Aplica la política y vigila la promesa. E[falsas alarmas en N casos] <= N/entre (Shiryaev-Roberts con reloj en casos).

    Opcional en el adaptador: veredicto(parada, estado) -> 0, 1 o None según lo consultado hasta 'estado'; la auditoría se corta en cuanto lo sabe.
    guarda()/Ejecutor(..., estado=...) conservan la vigilancia y la alarma si se reinicia el programa."""
    VECES = (1.5, 2, 3, 5, 10)
    def __init__(s, ad, pol, riesgo, entre=100_000, auditoria=.05, alta=None, sospecha=.1, semilla=None, estado=None):
        s.ad, s.pol, s.r, s.A, s.baja, s.alta, s.sos = ad, pol, riesgo, float(entre), auditoria, alta or auditoria, sospecha
        s.rng = random.Random(semilla); s.veces = [c for c in s.VECES if c * riesgo < 1]; s.R = [0.0] * len(s.veces); s.alarma = False; s.auditados = 0
        if estado: s.R, s.alarma, s.auditados = list(estado['R']), estado['alarma'], estado['auditados']
    def guarda(s): return dict(R=s.R, alarma=s.alarma, auditados=s.auditados)
    def observa(s, fallo):
        L = [1.0] * len(s.R) if fallo is None else [c if fallo else (1 - c * s.r) / (1 - s.r) for c in s.veces]
        s.R = [(x + 1) * l for x, l in zip(s.R, L)]
        if fallo is not None and sum(s.R) / len(s.R) >= s.A: s.alarma = True
    def caso(s, caso):
        n = (N.REFERENCIA if s.alarma else s.pol).corre(s.ad, Nodo(s.ad, s.ad.inicio(caso), 0, 0.0, False), False); g = n.g
        if s.alarma: return n, g
        if s.rng.random() < (s.alta if sum(s.R) / len(s.R) >= s.sos * s.A else s.baja):
            v = getattr(s.ad, 'veredicto', None); m = n; f = v(n.e, m.e) if v else None; s.auditados += 1
            while f is None and m.acc: m = m.hijo(s.ad, m.acc[0][0], False); f = v(n.e, m.e) if v else None
            g = m.g; s.observa(float(s.ad.fallo(n.e)) if f is None else float(f))
        else: s.observa(None)
        return n, g
