"""Rivales genericos con la misma interfaz que PhiCore: bosque, vecinos, lineal con retardos y n-gramas.
Cada uno elige sus ajustes con sus propios datos (aparta los ultimos episodios) y luego reajusta con todo.
`Campeon` los prueba todos con esos mismos datos y se queda con el mejor: es el rival a batir."""
import math, itertools
from collections import defaultdict, Counter
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor


def rasgos(ep, k, forma):
    "tabla de un episodio: k ultimas salidas, k-1 ultimos mandos, mando de ahora y cuantos pasos hay detras"
    return [fila([o for _, o in ep[:t]], [u for u, _ in ep[1:t]], ep[t][0], k, forma) for t in range(1, len(ep))]

def fila(os_, us, u, k, forma):
    c = [(a + b) / 2 for a, b, _ in forma['entrada']]; f = []
    for j in range(1, k + 1): f += os_[-j] if len(os_) >= j else os_[0]
    for j in range(1, k): f += us[-j] if len(us) >= j else c
    return f + list(u) + [min(len(os_) - 1, 3)]


class Bosque:
    nombre = 'bosque'
    ajustes = [dict(k=k, hoja=h, dif=d) for k in (1, 2, 3) for h in (1, 3) for d in (0, 1)]
    def __init__(s, forma, k, hoja, dif, arboles=30): s.f, s.k, s.h, s.d, s.a = forma, k, hoja, dif, arboles
    def ajusta(s, X, Y):
        s.e = [i for i, t in enumerate(s.f['salida']) if t == 'entero']; s.r = [i for i, t in enumerate(s.f['salida']) if t != 'entero']
        c = dict(n_estimators=s.a, min_samples_leaf=s.h, random_state=0, n_jobs=1, max_features=.7)
        if s.e: s.me = RandomForestClassifier(**c).fit(X, Y[:, s.e].astype(int) if len(s.e) > 1 else Y[:, s.e[0]].astype(int))
        if s.r: s.mr = RandomForestRegressor(**c).fit(X, Y[:, s.r] - s.d * X[:, s.r])
    def da(s, X):
        P = np.zeros((len(X), len(s.f['salida'])))
        if s.e: P[:, s.e] = s.me.predict(X).reshape(len(X), -1)
        if s.r: P[:, s.r] = s.mr.predict(X).reshape(len(X), -1) + s.d * X[:, s.r]
        return P


class Vecinos:
    nombre = 'vecinos'
    ajustes = [dict(k=k, v=v, dif=d, peso=p) for k in (1, 2, 3) for v in (1, 3, 6, 12) for d in (0, 1) for p in (1., 3.)]
    def __init__(s, forma, k, v, dif, peso): s.f, s.k, s.v, s.d, s.p = forma, k, v, dif, peso
    def ajusta(s, X, Y):
        w = np.ones(X.shape[1]); m = len(s.f['entrada']); w[-m - 1:-1] = s.p; s.e = w / (X.std(0) + 1e-9) * (X.std(0) > 1e-9); s.X, s.Y, s.O = X * s.e, Y, X[:, :Y.shape[1]]
    def da(s, X):
        P = np.zeros((len(X), s.Y.shape[1]))
        for i, x in enumerate(X):
            d = ((s.X - x * s.e)**2).sum(1); j = np.argsort(d, kind='stable')[:s.v]; w = 1 / (np.sqrt(d[j]) + 1e-3)
            for c, t in enumerate(s.f['salida']):
                if t == 'entero': y = s.Y[j, c]; q = np.unique(y); P[i, c] = q[np.argmax([w[y == a].sum() for a in q])]
                else: P[i, c] = w @ (s.Y[j, c] - s.d * s.O[j, c]) / w.sum() + s.d * x[c]
        return P


class Lineal:
    nombre = 'lineal'
    ajustes = [dict(k=k, grado=g, alfa=a) for k in (1, 2, 3) for g in (1, 2) for a in (1e-3, 1e-1, 3., 30.)]
    def __init__(s, forma, k, grado, alfa): s.f, s.k, s.g, s.al = forma, k, grado, alfa
    def _b(s, X):
        Z = (X - s.m) / s.s; B = [np.ones((len(Z), 1)), Z]
        if s.g == 2: i, j = np.triu_indices(Z.shape[1]); B.append(Z[:, i] * Z[:, j])
        return np.hstack(B)
    def ajusta(s, X, Y):
        s.m, s.s = X.mean(0), X.std(0) + 1e-9; B = s._b(X); s.lo, s.hi = Y.min(0), Y.max(0); s.t = [t == 'entero' for t in s.f['salida']]
        s.w = np.linalg.solve(B.T @ B + s.al * np.eye(B.shape[1]), B.T @ Y)
    def da(s, X): P = np.clip(s._b(X) @ s.w, s.lo, s.hi); P[:, s.t] = np.round(P[:, s.t]); return P


class Ngramas:
    nombre = 'ngramas'
    ajustes = [dict(k=k, cajas=c, minimo=m, solo=q) for k in (1, 2, 3) for c in (3, 5, 8) for m in (1, 2) for q in (0, 1)]
    def __init__(s, forma, k, cajas, minimo, solo): s.f, s.k, s.c, s.n, s.q = forma, k, cajas, minimo, solo
    def _cod(s, X): return np.stack([np.searchsorted(b, X[:, i]) if b is not None else X[:, i].astype(int) for i, b in enumerate(s.b)], 1)
    def ajusta(s, X, Y):
        nu, no = len(s.f['entrada']), Y.shape[1]; te = [e for *_, e in s.f['entrada']]; to = [t == 'entero' for t in s.f['salida']]
        ent = to * s.k + te * (s.k - 1) + te + [True]; s.b = [None if e else np.unique(np.quantile(X[:, i], np.arange(1, s.c) / s.c)) for i, e in enumerate(ent)]
        a = no * s.k; act = list(range(a + nu * (s.k - 1), a + nu * s.k)); s.to = to; s.ctx = []
        # contextos de mas largo a mas corto; con `solo` una salida mira su propio pasado y no el de las otras
        for c in range(no):
            L = []
            for k in range(s.k, 0, -1):
                L.append([j * no + i for j in range(k) for i in range(no) if not s.q or i == c] + [a + j * nu + i for j in range(k - 1) for i in range(nu)] + act)
            s.ctx.append(L + [act, []])
        C = s._cod(X); s.tab = []
        for c in range(no):
            T = []
            for q in s.ctx[c]:
                d = defaultdict(list)
                for f, y in zip(C[:, q].tolist(), Y[:, c]): d[tuple(f)].append(y)
                T.append({f: (len(v), Counter(v).most_common(1)[0][0] if to[c] else float(np.mean(v))) for f, v in d.items()})
            s.tab.append(T)
    def da(s, X):
        C = s._cod(X); P = np.zeros((len(X), len(s.to)))
        for i in range(len(X)):
            for c, (L, T) in enumerate(zip(s.ctx, s.tab)):
                for q, d in zip(L, T):
                    r = d.get(tuple(C[i, q].tolist()))
                    if r and (r[0] >= s.n or not q): P[i, c] = r[1]; break
        return P


class ModeloRival:
    def __init__(s, m, forma, sig, pf, nval, nombre): s.m, s.f, s.sig, s.pf, s.nv, s.nombre = m, forma, sig, pf, nval, nombre; s.bits = 0.
    def inicia(s, o0): return ((tuple(o0),), ())
    def predice(s, z, u):
        p = s.m.da(np.array([fila(z[0], z[1], u, s.m.k, s.f)], float))[0]; return tuple(int(round(v)) if t == 'entero' else float(v) for v, t in zip(p, s.f['salida']))
    def avanza(s, z, u, o): return (z[0] + (tuple(o),))[-3:] if len(z[0]) >= 3 else z[0] + (tuple(o),), (z[1] + (tuple(u),))[-3:]
    def logp(s, z, u, o):
        l = 0.
        for i, (a, b, t) in enumerate(zip(o, s.predice(z, u), s.f['salida'])):
            l += -.5 * ((a - b) / s.sig[i])**2 - math.log(s.sig[i] * 2.5066) if t == 'real' else math.log(1 - s.pf[i] if a == b else s.pf[i] / max(s.nv[i], 1))
        return max(l, -30.)
    def texto(s): return '%s %s' % (s.nombre, {k: v for k, v in vars(s.m).items() if isinstance(v, (int, float))})


class Rival:
    clases = (); nombre = 'rival'
    def __init__(s, semilla=0, largo=15, **_): s.semilla, s.largo = semilla, largo; s.estado = 'no lo se'; s.avisos, s.registro, s.C, s.eps = [], [], [], []
    def nuevo(s, forma): s.f = forma; s.eps = []; s.avisos, s.registro, s.C = [], [], []; s.estado = 'no lo se'; s.modelo = None
    def explora(s, mundo, n):
        r = np.random.default_rng([31, s.semilla]); g = 0
        while g < n:                                              # episodios al azar, como los del examen
            ep = [(None, tuple(mundo.reset()))]; g += 1
            while g < n and len(ep) <= s.largo:
                u = tuple(int(r.integers(a, b + 1)) if e else float(r.uniform(a, b)) for a, b, e in s.f['entrada']); ep.append((u, tuple(mundo.step(u)))); g += 1
            s.eps.append(ep)
        s.acaba()
    def acaba(s, *_, **__):
        "ajusta con lo visto; se puede llamar otra vez sin gastar observaciones"
        eps = [e for e in s.eps if len(e) > 1]; ent = [t == 'entero' for t in s.f['salida']]; nv = max(1, len(eps) // 4); tr, va = eps[:-nv], eps[-nv:]
        if not tr: return
        T = {k: [(np.array(rasgos(e, k, s.f), float), np.array([o for _, o in e[1:]], float)) for e in eps] for k in (1, 2, 3)}
        junta = lambda L: (np.vstack([a for a, _ in L]), np.vstack([b for _, b in L]))
        Yt, Yv = junta(T[1][:-nv])[1], junta(T[1][-nv:])[1]; esc = Yt.var(0) + 1e-12
        def pena(P): return float(np.mean([np.mean(P[:, i] != Yv[:, i]) if e else min(np.mean((P[:, i] - Yv[:, i])**2) / esc[i], 4.) for i, e in enumerate(ent)]))
        moda = np.array([Counter(Yt[:, i]).most_common(1)[0][0] if e else Yt[:, i].mean() for i, e in enumerate(ent)]); base = pena(np.tile(moda, (len(Yv), 1))); res = []
        for c in s.clases:
            for a in c.ajustes:
                if a.get('dif') and all(ent): continue            # diferencia solo tiene sentido con reales
                for reciente in (0, 1):                           # todo lo visto o solo lo mas nuevo, por si la ley cambio
                    L = T[a['k']][:-nv]; L = L[len(L) // 2 + 1:] if reciente else L
                    if not L: continue
                    try: m = c(s.f, **a); m.ajusta(*junta(L)); P = m.da(junta(T[a['k']][-nv:])[0]); res.append((pena(P), len(res), c, a, reciente, P))
                    except Exception as x: s.registro.append(repr(x))
        if not res: return
        p, _, c, a, rec, P = min(res, key=lambda q: q[:2]); L = T[a['k']]; L = L[(len(L) - nv) // 2 + 1:] if rec else L; X, Y = junta(L)
        m = c(s.f, **a, **(dict(arboles=100) if c is Bosque else {})); m.ajusta(X, Y)
        sig = np.sqrt(((P - Yv)**2).mean(0)) + 1e-6; pf = (np.sum(P != Yv, 0) + 1.) / (len(Yv) + 2.); nval = [len(np.unique(Y[:, i])) for i in range(Y.shape[1])]
        s.modelo = ModeloRival(m, s.f, sig, pf, nval, c.nombre); s.pena, s.base = p, base; s.registro.append('%s %s reciente=%d pena=%.3f base=%.3f' % (c.nombre, a, rec, p, base))
        s.estado = 'aprendido' if p < .05 * base else 'a medias' if p < .8 * base else 'no lo se'; s.C = [(p, 0., s.modelo, s)]
    def predictor(s): return s.modelo

class RivalBosque(Rival): clases = (Bosque,); nombre = 'bosque'
class RivalVecinos(Rival): clases = (Vecinos,); nombre = 'vecinos'
class RivalLineal(Rival): clases = (Lineal,); nombre = 'lineal'
class RivalNgramas(Rival): clases = (Ngramas,); nombre = 'ngramas'
class Campeon(Rival): clases = (Lineal, Vecinos, Ngramas, Bosque); nombre = 'campeon'
RIVALES = dict(bosque=RivalBosque, vecinos=RivalVecinos, lineal=RivalLineal, ngramas=RivalNgramas, campeon=Campeon)
