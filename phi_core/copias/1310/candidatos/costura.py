"""COSTURA (idea 18): une ecuacion, maquina de estados y programa dentro de una sola ley.   y = f_c(mandos reales) + g
(c, g) son etiquetas enteras que pone OTRO lenguaje (automatas o programas, sin tocarlos) mirando solo los mandos enteros.
 1 separa los datos en trozos (rectas, o una curva comun con saltos)   2 junta los trozos que solo difieren en una suma: etiquetas (clase, salto)
 3 la historia de etiquetas es un universo nuevo de salida entera: se la da tal cual a los lenguajes enteros   4 cose: log suma P(etiqueta) P(salida | etiqueta)
Solo se activa con UNA salida real y algun mando real. No usa la salida anterior dentro de la ecuacion (limite conocido, ver costura.md).
Reparte el tiempo: como mucho el 35 % en separar trozos y el resto entre las llamadas a los lenguajes enteros; todo cabe en `segundos`.
Uso como pieza: LENGUAJES. Uso como prueba de mundos propios: costura.py mundos familia desde hasta  (ver abajo)."""
import math, os, sys, time, itertools, importlib.util
import numpy as np
LN = lambda r, s: -.5 * (r / s) ** 2 - np.log(s * 2.5066)
def _base(X, g): return np.column_stack([np.ones(len(X))] + [X ** d for d in range(1, g + 1)])
def _em(B, y, W, comun, fin, vueltas=40):
    "mezcla de K leyes lineales en la base B. comun=True: misma curva y distinto salto. W = reparto inicial"
    K = W.shape[1]; n, p = B.shape
    for i in range(vueltas):
        pi = (W.sum(0) + 1) / (n + K)
        if comun:
            Z = np.vstack([np.column_stack([B[:, 1:], np.tile(np.eye(K)[k], (n, 1))]) for k in range(K)]); w = np.sqrt(W.T.ravel())
            q = np.linalg.lstsq(Z * w[:, None], np.tile(y, K) * w, rcond=None)[0]; Q = np.column_stack([np.r_[q[p - 1 + k], q[:p - 1]] for k in range(K)])
        else: Q = np.column_stack([np.linalg.lstsq(B * np.sqrt(W[:, k:k + 1]), y * np.sqrt(W[:, k]), rcond=None)[0] for k in range(K)])
        R = y[:, None] - B @ Q; s = math.sqrt((W * R * R).sum() / n) + 1e-4 * y.std() + 1e-9; L = np.log(pi) + LN(R, s); m = L.max(1, keepdims=True); W2 = np.exp(L - m); z = W2.sum(1, keepdims=True); W2 /= z
        quieto = i > 4 and abs(W2 - W).max() < 1e-4; W = W2
        if quieto or time.process_time() > fin: break
    ll = float((m + np.log(z)).sum()); par = (p - 1 + K if comun else p * K) + K
    return ll - .5 * par * math.log(n), Q, s, W
def _semillas(B, y, K, r):
    "pela: la recta que pasa por unos pocos puntos y a la que mas datos se pegan; se quitan y se repite"
    vivo = np.arange(len(y)); Q = []; p = B.shape[1]; tol = .06 * y.std()
    for _ in range(K):
        if len(vivo) < p + 2: return None
        I = np.array([r.choice(vivo, p, replace=False) for _ in range(60)])
        try: q = np.linalg.solve(B[I], y[I][:, :, None])[:, :, 0]
        except np.linalg.LinAlgError: q = np.array([np.linalg.lstsq(B[i], y[i], rcond=None)[0] for i in I])
        c = (abs(y[vivo][None, :] - q @ B[vivo].T) < tol).sum(1); q = q[int(c.argmax())]
        if not np.isfinite(q).all(): return None
        Q.append(q); vivo = vivo[abs(y[vivo] - B[vivo] @ q) >= tol]
    R = abs(y[:, None] - B @ np.array(Q).T); return np.eye(K)[R.argmin(1)]
def _crece(B, y, fin, tope=5):
    "curva comun con saltos, de menos a mas: parte en dos el grupo cuyos residuos mejor se separan y sigue mientras la cuenta mejore. Encuentra saltos raros (pocos datos) que un reparto en partes iguales no ve"
    n = len(y); act = _em(B, y, np.ones((n, 1)), True, fin); H = []
    while act[1].shape[1] < tope and n >= 4 * B.shape[1] + 4 * (act[1].shape[1] + 1) and time.process_time() < fin:
        q, Q, sd, W = act; a = W.argmax(1); K = Q.shape[1]; mej = None
        for k in range(K):
            i = np.flatnonzero(a == k)
            if len(i) < 8: continue
            e = y[i] - B[i] @ Q[:, k]; c = np.quantile(e, [.25, .75])
            for _ in range(12):
                z = abs(e - c[1]) < abs(e - c[0])
                if z.all() or not z.any(): break
                c = np.array([e[~z].mean(), e[z].mean()])
            if z.all() or not z.any(): continue
            W2 = np.zeros((n, K + 1)); W2[np.arange(n), a] = 1.; W2[i[z], k] = 0.; W2[i[z], K] = 1.; h = _em(B, y, W2, True, fin)
            if np.isfinite(h[0]) and (mej is None or h[0] > mej[0]): mej = h
        if mej is None or mej[0] <= q: break
        act = mej; H.append(mej)
    return H
class Cosida:
    nombre = 'cosida'
    def __init__(s, g, C, G, s2, BB, ent, rea, leyes, my, sy):
        s.g, s.C, s.G, s.s, s.BB, s.ent, s.rea, s.leyes, s.my, s.sy = g, C, G, s2, BB, ent, rea, leyes, my, sy; s.bits = 16. * (C.size + len(G)) + sum(b.bits for b in BB)
    def _pu(s, u): return tuple(int(u[i]) for i in s.ent) or (0,)
    def inicia(s, o): return tuple(b.inicia((0,)) for b in s.BB)
    def _lp(s, z, u):
        "log P(clase, salto) segun los lenguajes enteros, normalizada sobre las etiquetas que existen"
        v = s._pu(u); L = []
        for b, x, n in zip(s.BB, z, (s.C.shape[0], len(s.G))): l = np.array([max(-30., float(b.logp(x, v, (i,)))) for i in range(n)]); m = l.max(); L.append(l - m - math.log(np.exp(l - m).sum()))
        return L[0][:, None] + L[1][None, :]
    def _mu(s, u): return (_base(np.array([[u[i] for i in s.rea]], float), s.g) @ s.C.T).T + s.G[None, :]
    def predice(s, z, u): L = s._lp(z, u); i = np.unravel_index(L.argmax(), L.shape); return (float(s._mu(u)[i]),)
    def logp(s, z, u, o):
        "densidad honrada: mezcla sobre etiquetas de gaussianas, con un 1 % de cola ancha para lo que ninguna pieza explica"
        L = s._lp(z, u) + LN(o[0] - s._mu(u), s.s); m = L.max(); r = m + math.log(np.exp(L - m).sum()); return max(-30., float(np.logaddexp(r + math.log(.99), math.log(.01) + LN(o[0] - s.my, s.sy))))
    def avanza(s, z, u, o): L = s._lp(z, u) + LN(o[0] - s._mu(u), s.s); i = np.unravel_index(L.argmax(), L.shape); v = s._pu(u); return tuple(b.avanza(x, v, (int(k),)) for b, x, k in zip(s.BB, z, i))
    def texto(s): return f"y = f_c(x) + g; {s.C.shape[0]} ecuaciones, {len(s.G)} saltos; clase: {s.leyes[0]}, salto: {s.leyes[1]}"
class _Fija:
    bits = 0.
    def inicia(s, o): return 0
    def avanza(s, z, u, o): return 0
    def logp(s, z, u, o): return 0.
def _enteros():
    "los lenguajes enteros de la maquina, tal cual (los que ya cargo el nucleo, o cargados desde phi_core/lenguajes)"
    L = []
    for n in ('automatas', 'programas'):
        m = sys.modules.get('lenguajes_' + n)
        if m is None:
            sp = importlib.util.spec_from_file_location('lenguajes_' + n, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lenguajes', n + '.py')); m = importlib.util.module_from_spec(sp); sys.modules[sp.name] = m; sp.loader.exec_module(m)
        L += [l for l in m.LENGUAJES if l.nombre == n]
    return L
class Costura:
    nombre = 'costura'
    def __init__(s, enteros=None): s.B = enteros
    def aplica(s, f): return f['salida'] == ['real'] and any(not e for _, _, e in f['entrada'])
    def ajusta(s, E, forma, memoria, segundos):
        if s.B is None: s.B = _enteros()                 # la primera vez puede tardar en cargar: no cuenta como tiempo de pensar
        t0 = time.process_time(); fin = t0 + .35 * segundos
        ent = [i for i, e in enumerate(forma['entrada']) if e[2]]; rea = [i for i, e in enumerate(forma['entrada']) if not e[2]]; E = [e for e in E if len(e) > 1]; P = [(u, o) for e in E for u, o in e[1:]]; r = np.random.default_rng(len(P))
        if len(P) < 16: return []
        X = np.array([[u[i] for i in rea] for u, _ in P], float); y = np.array([o[0] for _, o in P], float); H = []
        if y.std() < 1e-9 or X.std() < 1e-9: return []
        conf = [(1, False, k) for k in range(2, 7)] + [(d, True, k) for d in (3, 7) for k in range(2, 5)]
        for vuelta in range(3):
            for g, comun, K in conf:
                if time.process_time() > fin: break
                B = _base(X, g)
                if len(y) < 4 * B.shape[1] + 4 * K: continue
                if comun and vuelta == 0:
                    if K == 2: H += [h + (g, comun) for h in _crece(B, y, fin)]
                    continue
                if comun: e = y - B @ np.linalg.lstsq(B, y, rcond=None)[0]; W = np.eye(K)[np.argsort(np.argsort(e + 1e-9 * r.random(len(e)))) * K // len(e)] if vuelta == 1 else r.dirichlet(np.ones(K) * .3, len(y))
                else: W = _semillas(B, y, K, r)
                if W is not None: H.append(_em(B, y, W, comun, fin) + (g, comun))
        H = [h for h in H if np.isfinite(h[0]) and np.isfinite(h[1]).all()]
        if not H: return []
        q, Q, sd, W, g, comun = max(H, key=lambda h: h[0]); K = Q.shape[1]; Q = Q.T; se = sd / math.sqrt(len(y) / K) / X.std()
        # cociente: dos trozos con la misma forma son una clase; los saltos parecidos son el mismo salto
        cl = []; c = []
        for k in range(K):
            j = next((j for j, a in enumerate(cl) if np.abs(Q[k, 1:] - Q[a, 1:]).max() < 6 * se), None) if not comun else (0 if cl else None)
            if j is None: cl.append(k); j = len(cl) - 1
            c.append(j)
        C = np.array([np.r_[0., Q[a, 1:]] for a in cl]); sal = Q[:, 0]; G = []; gg = []
        for k in range(K):
            j = next((j for j, a in enumerate(G) if abs(a - sal[k]) < 6 * sd / math.sqrt(len(y) / K)), None)
            if j is None: G.append(sal[k]); j = len(G) - 1
            gg.append(j)
        if len(cl) == K or len(cl) * len(G) > K: C = Q; G = [0.]; c = list(range(K)); gg = [0] * K          # sin suma comun: solo clases
        et = W.argmax(1); M = []; op = []; f2 = dict(entrada=[forma['entrada'][i] for i in ent] or [(0, 0, True)], salida=['entero']); B2 = [l for l in s.B if l.aplica(f2)]
        hilos = [(lab, n) for lab, n in ((c, len(C)), (gg, len(G)))]; quedan = sum(n > 1 for _, n in hilos) * len(B2)
        for lab, n in hilos:
            if n == 1: op.append([('fija', _Fija())]); continue
            it = iter(et); D = [[(None, (0,))] + [(tuple(int(u[i]) for i in ent) or (0,), (int(lab[next(it)]),)) for u, _ in e[1:]] for e in E]; w = []
            for l in B2:
                resto = (t0 + .92 * segundos - time.process_time()) / max(1, quedan); quedan -= 1
                if resto < .03: continue
                try: w += [(l.nombre, m) for m in l.ajusta(D, f2, {}, .8 * resto)[:1]]
                except Exception: pass
            if not w: return []
            op.append(w)
        my, sy = float(y.mean()), float(y.std()) * 1.5 + 1e-6
        for a, b in itertools.product(*op): M.append(Cosida(g, C, np.array(G), sd, (a[1], b[1]), ent, rea, (a[0], b[0]), my, sy))
        return M[:8]
LENGUAJES = [Costura()]

# ====================================================================== mundos propios (escritos ANTES de mirar ningun resultado)
# Uso: costura.py mundos familia desde hasta   -> una linea JSON por (semilla, brazo). Brazos: la maquina tal cual y la maquina + costura, en el bucle entero (nucleo.examina, 300 obs).
# Desarrollo: semillas 1-3. Medida: semillas 400 en adelante, que no se usan para nada mas.
# Donde deberia notarse:  elige (maquina de 4 estados elige entre 4 rectas), salto (curva comun + salto de una maquina de 3 estados),
#   programa (una cuenta sin memoria sobre dos mandos enteros elige entre 3 rectas), reloj (sin mando entero: el trozo rota solo, periodo 3), planos (dos mandos reales, 3 planos).
# Donde NO deberia notarse ni estorbar:  una (una sola ecuacion), azar (ruido: debe decir 'no lo se'), previa (la salida anterior entra en la ecuacion: incumple),
#   muda (una recta que cambia de ley tras 170 observaciones: tiene que seguir avisando), curvas (maquina elige entre recta, parabola y seno: incumple).
class _Mundo:
    def __init__(s, fam, sem):
        r = np.random.default_rng([1818, sem, len(fam), ord(fam[0]), ord(fam[-1])]); s.r = np.random.default_rng([1819, sem]); s.fam = fam; s.sd = .05; s.tol = .2; s.n = 0
        n = s.ne = dict(elige=4, salto=3, reloj=3, planos=3, curvas=3).get(fam, 3)
        s.forma = dict(entrada=dict(programa=[(0, 5, True), (0, 5, True), (-2., 2., False)], reloj=[(-2., 2., False)], planos=[(0, 2, True), (-2., 2., False), (-2., 2., False)]).get(fam, [(0, 2, True), (-2., 2., False)]), salida=['real'])
        while True:
            s.T = r.integers(0, n, (n, 3)); v = {0}
            for _ in range(5): v |= {int(q) for p in v for q in s.T[p]}
            if len(v) == n and all(len(set(s.T[:, a])) > 1 for a in range(3)): break
        while True:
            s.a = r.uniform(-2, 2, 4); s.b = r.uniform(-2, 2, 4); s.a2 = r.uniform(-1.5, 1.5, 4)
            if min(abs(s.a[i] - s.a[j]) for i in range(4) for j in range(i)) > .4 and min(abs(s.b[i] - s.b[j]) for i in range(4) for j in range(i)) > .5: break
        s.w = r.uniform(1., 2.5); s.p = int(r.integers(3)); s.c = [int(x) for x in r.integers(1, 4, 2)]
    def _g(s, a, b): return [(a + b) % 3, (s.c[0] * a + s.c[1] * b) % 3, min(2, abs(a - b))][s.p]
    def reset(s): s.n += 1; s.q = 0; s.y = 0.; return (0.,)
    def limpio(s, u):
        x = u[-1]; f = s.fam; q = s.q
        if f == 'elige': return (s.a[q] * x + s.b[q],)
        if f == 'salto': return (math.sin(s.w * x) + .4 * x + s.b[q],)
        if f == 'programa': i = s._g(u[0], u[1]); return (s.a[i] * x + s.b[i],)
        if f == 'reloj': return (s.a[q] * x + s.b[q],)
        if f == 'planos': return (s.a[q] * u[1] + s.a2[q] * u[2] + s.b[q],)
        if f == 'una': return (s.a[0] * x + .5 * s.b[1] * u[0] + math.sin(s.w * x),)
        if f == 'previa': return (.6 * s.y + s.a[0] * x * .5 + .3 * u[0],)
        if f == 'muda': return ((s.a[1] if s.n > 170 else s.a[0]) * x + (s.b[1] if s.n > 170 else s.b[0]) + .4 * u[0],)
        if f == 'curvas': return ((s.a[0] * x, s.a[1] * (x * x - 1.5), 1.5 * math.sin(2 * x + s.w))[q] + s.b[q],)
        return (0.,)
    def step(s, u):
        v = s.limpio(u)[0]; s.n += 1; y = v + s.r.normal() * (1. if s.fam == 'azar' else s.sd); s.q = (s.q + 1) % 3 if s.fam == 'reloj' else int(s.T[s.q, u[0] % 3]); s.y = y; return (y,)
if __name__ == '__main__' and len(sys.argv) > 4 and sys.argv[1] == 'mundos':
    import json
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import nucleo
    fam = sys.argv[2]; L0 = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x]
    for sem in range(int(sys.argv[3]), int(sys.argv[4])):
        for brazo, L in (('base', L0), ('costura', L0 + [Costura()])):
            r = nucleo.examina(_Mundo(fam, sem), nucleo.PhiCore(list(L), semilla=sem), n=300); r.update(fam=fam, sem=sem, brazo=brazo); print(json.dumps(r, default=str), flush=True)
