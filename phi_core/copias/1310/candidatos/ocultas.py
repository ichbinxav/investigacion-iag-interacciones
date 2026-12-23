"""Lenguaje candidato 'ocultas' para PHI CORE (ideas 15 y 04 juntas). Pieza opcional: LENGUAJES al final.
 15) Variable oculta: y = g[tipo(cosa), contexto]. 'cosa' es una columna con muchos valores (un nombre, un sitio, un estado) que actua a traves de
     pocos tipos. Se crea solo si la evidencia total gana a 'cada cosa es un mundo' y a 'no hay cosas'; cada cosa paga log k por su nombre.
     De cada cosa se guarda la duda sobre su tipo, y dentro de un episodio lo que se va viendo de ella la afina.
 04) Forma del error: si la distribucion de lo que queda sin explicar cambia con algo del pasado (salida o mando anterior, reloj, cuantas veces se ha
     pulsado cada mando, modulo 2 y 3), ESA es la pieza que falta, y se anade como cosa o como parte del contexto. Si no cambia con nada, no falta nada.
 Rival dentro (correccion del refutador): 'vecinos' predice con las cosas parecidas sin inventar nada. Se devuelven los dos y el nucleo elige.
 Para medir: OCULTAS=tipos|vecinos|todo (por defecto todo), OCULTAS_04=0 apaga la forma del error.
 Prueba en mundos propios: python ocultas.py mundo semilla brazo   (brazo: base, todo, vecinos, tipos, sin04; con 'dos' se mide la memoria)"""
import math, os, sys, time
import numpy as np
from scipy.special import gammaln
A = .05; KMAX = 6; OTRO = 50.
# ---------- lo que se puede mirar en cada paso. Estado z = (salida, salida anterior, mando anterior, paso, cuentas de mandos, lo visto en el episodio)
def _ini(o, nc): return (tuple(int(x) for x in o), None, None, 0, (0,) * nc, ())
def _av(z, u, o, cu): return (tuple(int(x) for x in o), z[0], tuple(int(x) for x in u), z[3] + 1, tuple(n + (u[i] == v) for n, (i, v) in zip(z[4], cu)), z[5])
def _val(sp, z, u):
    q = sp[0]
    if q == 's': return z[0][sp[1]]
    if q == 'u': return int(u[sp[1]])
    if q == 'a': return z[1][sp[1]] if z[1] is not None else -1
    if q == 'v': return z[2][sp[1]] if z[2] is not None else -1
    if q == 't': return z[3] % sp[1] if sp[1] else min(z[3], 15)
    return z[4][sp[1]] % sp[2]
def _nom(sp): return {'s': 's%d', 'u': 'u%d', 'a': 'salida_anterior%d', 'v': 'mando_anterior%d'}[sp[0]] % sp[1] if sp[0] in 'suav' else ('paso%%%d' % sp[1] if sp[1] else 'paso') if sp[0] == 't' else 'veces(u%d=%d)%%%d' % (sp[3], sp[4], sp[2])
# ---------- evidencia y agrupacion
def _evid(C):
    q = C.shape[-1]; t = C.sum(-1); return float((gammaln(C + A) - gammaln(A)).sum() - (gammaln(t + A * q) - gammaln(A * q)).sum())
def _puntos(I, h, G):
    "lo bien que casa cada cosa con cada tipo, quitando sus propias cuentas del suyo para no darse la razon"
    n, k = len(I), len(G); Gt = G.sum(2); S = I.reshape(n, -1) @ (np.log(G + A) - np.log(Gt + A * G.shape[2])[..., None]).reshape(k, -1).T
    Go = np.maximum(G[h] - I, 0.); S[np.arange(n), h] = (I * (np.log(Go + A) - np.log(Go.sum(2) + A * G.shape[2])[..., None])).sum((1, 2)); return S
def _junta(I, h, G0):
    G = G0.copy(); np.add.at(G, h, I); return G
def _tipos(I, k, G0, r, vueltas=22):
    n = len(I)
    if k == 1: return np.zeros(n, int)
    h = _puntos(I, np.zeros(n, int), G0 + 0.).argmax(1) if G0.sum() > 0 else r.integers(0, k, n)
    if G0.sum() > 0: h = (I.reshape(n, -1) @ (np.log(G0 + A) - np.log(G0.sum(2) + A * G0.shape[2])[..., None]).reshape(k, -1).T).argmax(1)
    for v in range(vueltas + 12):
        T = max(0., 1.5 * (1 - v / (vueltas * .6))); S = _puntos(I, h, _junta(I, h, G0))
        if T > 0: S = S + T * r.gumbel(size=S.shape)
        nh = S.argmax(1)
        if T == 0 and (nh == h).all(): break
        h = np.where(r.random(n) < .5, nh, h)        # de media en media: cambiar todas a la vez hace bailar
    return h
def _par(xi, nx, ci, nc, yi, q, r, G0=None, tope=None):
    "mejor numero de tipos para y = g[tipo(x), c]. Devuelve dict con la evidencia total (comparable entre columnas), k, h, G y la de 'cada cosa un mundo'"
    I = np.zeros((nx, nc, q)); np.add.at(I, (xi, ci, yi), 1); m = None
    for k in range(1, min(KMAX, nx) + 1):
        if tope is not None and time.process_time() > tope and m is not None: break
        Gk = np.zeros((k, nc, q))
        if G0 is not None: j = min(k, len(G0)); Gk[:j] = G0[:j]
        b = _evid(Gk)
        for _ in range(1 if k == 1 else 2):
            h = _tipos(I, k, Gk, r); G = _junta(I, h, Gk); s = _evid(G) - b - nx * math.log(k) - math.log(KMAX)
            if m is None or s > m['tot']: m = dict(tot=s, k=k, h=h, G=G, G0=Gk)
        if k == 1: k1 = m['tot']
        if k >= m['k'] + 2: break
    m.update(I=I, solo=_evid(I), k1=k1); return m
# ---------- modelos
class _Base:
    def __init__(s, L, cu): s.L, s.cu, s.bits = L, cu, 12. * len(L)
    def inicia(s, o): return _ini(o, len(s.cu))
    def _donde(s, l, z, u):
        c = l['C'].get(tuple(_val(sp, z, u) for sp in l['c'])); xv = None if l['x'] is None else _val(l['x'], z, u); return xv, c
    def predice(s, z, u): return tuple(l['V'][int(s._p(i, z, u)[:-1].argmax())] for i, l in enumerate(s.L))
    def logp(s, z, u, o):
        r = 0.
        for i, (l, y) in enumerate(zip(s.L, o)): p = s._p(i, z, u); j = l['Vi'].get(int(y)); r += math.log(p[j]) if j is not None else math.log(p[-1] / OTRO)
        return max(-30., r)
class Ley(_Base):
    "tipos ocultos. Por salida: cosa x, contexto c, creencia W sobre el tipo de cada cosa, tabla P[tipo, contexto, valor]"
    def _p(s, i, z, u):
        l = s.L[i]; xv, c = s._donde(l, z, u); w = l['W'][l['X'][xv]] if xv in l['X'] else l['W0']
        if xv is not None and z[5]:
            v = [(a, b) for j, x, a, b in z[5] if j == i and x == xv]
            if v:
                w = w * np.prod([l['P'][:, a, b] for a, b in v], 0); t = w.sum(); w = w / t if t > 0 else l['W0']
        return w @ (l['P'][:, c] if c is not None else l['Pm'])
    def avanza(s, z, u, o):
        ep = z[5]
        for i, l in enumerate(s.L):
            if l['x'] is not None:
                xv, c = s._donde(l, z, u)
                if c is not None: ep = (ep + ((i, xv, c, l['Vi'].get(int(o[i]), len(l['V']))),))[-12:]
        return _av(z, u, o, s.cu)[:5] + (ep,)
    def texto(s): return ' ; '.join(f"y{i}=g[{_nom(l['c'][0]) if len(l['c']) == 1 else '(' + ','.join(_nom(c) for c in l['c']) + ')'}]" if l['x'] is None else f"y{i}=g[tipo({_nom(l['x'])}),{','.join(_nom(c) for c in l['c'])}] con {len(l['W0'])} tipos ocultos {dict((v, int(l['W'][j].argmax())) for v, j in list(l['X'].items())[:12])}" for i, l in enumerate(s.L))
class LeyV(_Base):
    "vecinos: cada cosa predice con las filas de las que casan con lo suyo. No inventa nada"
    def _p(s, i, z, u):
        l = s.L[i]; xv, c = s._donde(l, z, u)
        if c is None: return l['Qu']
        return l['Q'][l['X'][xv], c] if xv in l['X'] else l['Q0'][c]
    def avanza(s, z, u, o): return _av(z, u, o, s.cu)
    def texto(s): return ' ; '.join(f"y{i}=como las {_nom(l['x'])} parecidas, en {','.join(_nom(c) for c in l['c'])}" if l['x'] is not None else f'y{i}=g[contexto]' for i, l in enumerate(s.L))
def _prob(G): q = G.shape[-1]; return (np.concatenate([G, np.zeros(G.shape[:-1] + (1,))], -1) + A) / (G.sum(-1, keepdims=True) + A * (q + 1))
# ---------- el lenguaje
class Ocultas:
    nombre = 'ocultas'
    def aplica(s, f): return len(f['salida']) > 0 and all(t == 'entero' for t in f['salida']) and all(e for *_, e in f['entrada']) and len(f['salida']) + len(f['entrada']) > 1
    def ajusta(s, E, forma, mem, seg):
        t0 = time.process_time(); tope = t0 + min(seg, 1.2) * .7; modo = os.environ.get('OCULTAS', 'todo'); r = np.random.default_rng(15)
        d, ne = len(forma['salida']), len(forma['entrada']); cu = [(i, v) for i, (a, b, _) in enumerate(forma['entrada']) if b - a + 1 <= 5 for v in range(int(a), int(b) + 1)]
        base = [('s', j) for j in range(d)] + [('u', i) for i in range(ne)]
        past = [('a', j) for j in range(d)] + [('v', i) for i in range(ne)] + [('t', 0), ('t', 2), ('t', 3)] + [('n', j, p, i, v) for j, (i, v) in enumerate(cu) for p in (2, 3)]
        F = {sp: [] for sp in base + past}; Y = [[] for _ in range(d)]
        for e in E:
            z = _ini(e[0][1], len(cu))
            for u, o in e[1:]:
                for sp in F: F[sp].append(_val(sp, z, u))
                for j in range(d): Y[j].append(int(o[j]))
                z = _av(z, u, o, cu)
        if len(Y[0]) < 20: return []
        K = {}
        def cod(c):
            "codigo de un contexto (tupla de columnas): (claves, indice por fila)"
            if c not in K:
                v = list(zip(*[F[sp] for sp in c])); k = sorted(set(v)); m = {x: i for i, x in enumerate(k)}; K[c] = (k, np.array([m[x] for x in v]))
            return K[c]
        nv = {sp: len(set(F[sp])) for sp in F}; cosas = [x for x in base if 4 <= nv[x] <= 300]; L, hay = [], False
        for j in range(d):
            V = sorted(set(Y[j])); Vi = {v: i for i, v in enumerate(V)}; yi = np.array([Vi[y] for y in Y[j]]); q = len(V)
            if q > 24: return []
            def prueba(x, c, G0=None, CV=None):
                if time.process_time() > tope: return None
                kx, xi = cod((x,)); kc, ci = cod(c); y_, q_, V_ = yi, q, V
                if CV is not None: mc = {k: i for i, k in enumerate(CV[0])}; ci = np.array([mc[kc[i]] for i in ci]); kc = CV[0]; mv = {v: i for i, v in enumerate(CV[1])}; y_ = np.array([mv[y] for y in Y[j]]); V_ = CV[1]; q_ = len(V_)
                if len(kx) * len(kc) * q_ > 40000 or len(kc) > 80: return None
                m = _par(xi, len(kx), ci, len(kc), y_, q_, r, G0, tope); m.update(x=x, c=c, kx=[k[0] for k in kx], kc=kc, xi=xi, ci=ci, yi=y_, V=V_); return m
            def tabla(c):
                kc, ci = cod(c)
                if len(kc) > 80: return None
                G = np.zeros((1, len(kc), q)); np.add.at(G, (0, ci, yi), 1); return dict(tot=_evid(G) - math.log(KMAX), k=1, G=G, x=None, c=c, kc=kc, ci=ci, yi=yi, V=V, h=None)
            # 1) columnas visibles: los pares (cosa, contexto) que mas prometen, por lo que explicaria la tabla entera
            ctx = lambda x: [(c,) for c in base if c != x and 2 <= nv[c] <= 60] + ([tuple(c for c in base if c != x)] if len(base) > 2 else [])
            P = []
            for x in cosas:
                for c in ctx(x):
                    kx, xi = cod((x,)); kc, ci = cod(c)
                    if len(kx) * len(kc) * q <= 40000 and len(kc) <= 80: I = np.zeros((len(kx), len(kc), q)); np.add.at(I, (xi, ci, yi), 1); P.append((-_evid(I), x, c))
            P.sort(key=lambda p: p[0]); R = [m for _, x, c in P[:3] for m in [prueba(x, c)] if m]
            T = [t for t in [tabla((c,)) for c in base if nv[c] <= 60] + ([tabla(tuple(base))] if len(base) > 1 else []) if t]
            for _, x, c in P[:2]:          # piezas heredadas de otro universo: la misma g con otras cosas
                for CV, G0 in mem.get('g', [])[-3:]:
                    if set(cod(c)[0]) <= set(CV[0]) and set(V) <= set(CV[1]): R += [m for m in [prueba(x, c, G0, CV)] if m]
            mej = lambda Q: max(Q, key=lambda m: m['tot']) if Q else None
            # 2) forma del error: con que cosa del pasado cambia lo que queda sin explicar
            if os.environ.get('OCULTAS_04', '1') != '0' and time.process_time() < tope:
                b = mej(R + T)
                if b is not None:
                    g = b['h'][b['xi']] * len(b['kc']) + b['ci'] if b['x'] is not None else b['ci']; ng = int(g.max()) + 1; qq = len(b['V'])
                    def gana(sp):
                        kf, fi = cod((sp,))
                        if not 2 <= len(kf) <= 64: return -1.
                        C = np.zeros((ng * len(kf), qq)); np.add.at(C, (g * len(kf) + fi, b['yi']), 1); C0 = np.zeros((ng, qq)); np.add.at(C0, (g, b['yi']), 1); return _evid(C) - _evid(C0)
                    G = sorted(((gana(sp), sp) for sp in past), key=lambda t: -t[0])
                    for gan, sp in G[:2]:
                        if gan <= 3 + math.log(len(past)): break
                        bc = b['c']; Cn = [(b['x'], bc + (sp,))] if b['x'] is not None else [(x, bc + (sp,)) for x in cosas if x not in bc][:2]
                        if 4 <= nv[sp] <= 300: Cn += [(sp, c) for c in [(u,) for u in base if 2 <= nv[u] <= 60][:3] + ([tuple(base)] if len(base) > 1 else [])]
                        R += [m for x, c in Cn for m in [prueba(x, c)] if m]; T += [t for t in [tabla(bc + (sp,)), tabla((sp,))] if t]
            b, t = mej(R), mej(T)
            if b is not None and b['k'] > 1 and b['tot'] > b['solo'] and (t is None or b['tot'] > t['tot']):
                hay = True; W = _puntos(b['I'], b['h'], b['G']) + np.log(np.bincount(b['h'], minlength=b['k']) + .5); W = np.exp(W - W.max(1, keepdims=True)); W /= W.sum(1, keepdims=True)
                P_ = _prob(b['G']); l = dict(x=b['x'], c=b['c'], X={v: i for i, v in enumerate(b['kx'])}, C={k: i for i, k in enumerate(b['kc'])}, V=b['V'], W=W, W0=W.mean(0), P=P_, Pm=P_.mean(1), G=b['G'], kc=b['kc'])
                I = b['I']; lp = np.log(_prob(I))[..., :-1]; S = np.einsum('xcy,zcy->xz', I, lp); S = np.exp(S - S.max(1, keepdims=True)); l['Q'] = _prob(np.einsum('xz,zcy->xcy', S, I)); l['Q0'] = _prob(I.sum(0))
            elif t is not None: P_ = _prob(t['G']); l = dict(x=None, c=t['c'], X={}, C={k: i for i, k in enumerate(t['kc'])}, V=t['V'], W=np.ones((1, 1)), W0=np.ones(1), P=P_, Pm=P_.mean(1), Q0=P_[0])
            else: return []
            l['Vi'] = {v: i for i, v in enumerate(l['V'])}; l['Qu'] = np.full(len(l['V']) + 1, 1. / (len(l['V']) + 1)); L.append(l)
        if not hay: return []
        return ([Ley(L, cu)] if modo != 'vecinos' else []) + ([LeyV(L, cu)] if modo != 'tipos' else [])
    def recuerda(s, m, E, mem):
        if isinstance(m, Ley): mem['g'] = (mem.get('g', []) + [((l['kc'], l['V']), l['G']) for l in m.L if l['x'] is not None])[-4:]
LENGUAJES = [Ocultas()]
# ---------- mundos propios (escritos antes de mirar resultados). Desarrollo: semillas 0 a 3. Medida: 20 en adelante
class Mundo:
    """cosas: y=g[tipo(cosa),contexto] 40x12, 4 tipos, 5 valores, sin estado. ruido: lo mismo con 5 % de salidas al azar. estado: s'=g[tipo(s),mando] 24x8.
    pasado: y=g[tipo(cosa ANTERIOR), contexto de ahora] 20x6. interruptor: un boton cambia un interruptor que no se ve; y=g[tipo(cosa), interruptor] 24 cosas.
    controles: tablazar (tabla 40x12 al azar, sin tipos) y formula (y=(3a+2b)%5)."""
    tol = 0.
    def __init__(s, tipo, sem, baraja=0):
        r = np.random.default_rng([915, sem]); s.r = np.random.default_rng([916, sem, baraja]); s.tipo = tipo; s.n, s.m = dict(estado=(24, 8), pasado=(20, 6), interruptor=(24, 2)).get(tipo, (40, 12)); q = s.n if tipo == 'estado' else 5
        while 1:
            s.g = r.integers(0, q, (4, s.m))
            if len({tuple(f) for f in s.g}) == 4: break
        h = np.r_[np.arange(4), r.integers(0, 4, s.n - 4)]; s.h = s.r.permutation(h) if baraja else h; s.F = r.integers(0, 5, (s.n, s.m)) if tipo == 'tablazar' else s.g[s.h]
        s.forma = dict(entrada=[(0, s.m - 1, True)] if tipo == 'estado' else [(0, s.n - 1, True), (0, s.m - 1, True)], salida=['entero'])
    def reset(s): s.e = int(s.r.integers(0, s.n)) if s.tipo == 'estado' else 0; s.ant = int(s.r.integers(0, s.n)); s.sw = 0; return (s.e,)
    def limpio(s, u):
        if s.tipo == 'estado': return (int(s.F[s.e, u[0]]),)
        if s.tipo == 'formula': return ((3 * u[0] + 2 * u[1]) % 5,)
        if s.tipo == 'pasado': return (int(s.F[s.ant, u[1]]),)
        if s.tipo == 'interruptor': return (int(s.F[u[0], (s.sw + u[1]) % 2]),)
        return (int(s.F[u[0], u[1]]),)
    def step(s, u):
        o = s.limpio(u); s.e = o[0]; s.ant = u[0]
        if s.tipo == 'interruptor': s.sw = (s.sw + u[1]) % 2
        return (int(s.r.integers(5)),) if s.tipo == 'ruido' and s.r.random() < .05 else o
if __name__ == '__main__':
    import json
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import nucleo
    tipo, sem, brazo = sys.argv[1], int(sys.argv[2]), sys.argv[3]; n = int(os.environ.get('N', 300)); L = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x]
    if brazo != 'base': os.environ['OCULTAS'] = brazo if brazo in ('tipos', 'vecinos') else 'todo'; os.environ['OCULTAS_04'] = '0' if brazo == 'sin04' else '1'; L = L + [Ocultas()]
    if tipo == 'dos':      # memoria: primero 300 observaciones de 'cosas'; luego la misma g con las cosas barajadas y solo 90. brazo 'olvida' = con la pieza y sin memoria
        q = nucleo.PhiCore(L, semilla=sem, memoria=sys.argv[-1] != 'olvida'); a = nucleo.examina(Mundo('cosas', sem), q, 300); b = nucleo.examina(Mundo('cosas', sem, 1), q, 90); b.update(primero=a['acierto'])
    else: b = nucleo.examina(Mundo(tipo, sem), nucleo.PhiCore(L, semilla=sem), n)
    b.update(tipo=tipo, k=sem, brazo=brazo if sys.argv[-1] != 'olvida' else 'olvida', n=n); print(json.dumps(b, default=str))
