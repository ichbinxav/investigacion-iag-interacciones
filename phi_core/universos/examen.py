"""EXAMEN CIEGO de PHI CORE. Quien construye lenguajes NO debe leer este archivo.
Cada universo: ley pura `ley(z, u, n) -> (z2, salida limpia)`; solo reset/step gastan y mueven el estado.
Los nombres son neutros a proposito. `sabio(u)` conoce la ley: es el techo, no un rival."""
import math
import numpy as np


class Universo:
    fam = 0; ent = []; sal = []; ultimo = None
    def __init__(s, semilla):
        s.r = np.random.default_rng([7001, s.fam, semilla])      # sortea la ley
        s.q = np.random.default_rng([7002, s.fam, semilla])      # sortea episodios y ruido
        s.n = 0; s.z = None; s.sortea(s.r); s.forma = dict(entrada=list(s.ent), salida=list(s.sal))
        s.pf = float(s.r.uniform(.01, .03)); s.tol = 0.; s.sig = 0.
        if 'real' in s.sal:                                       # tolerancia = 15 % de lo que se mueve la salida
            r = np.random.default_rng([7003, s.fam, semilla]); Y = []
            for _ in range(40):
                z = s.ini(r)
                for _ in range(15): z, y = s.ley(z, s.azar(r), 10**9); Y.append(y)
            s.tol = float(.15 * np.std(np.array(Y, float), 0).mean()); s.sig = s.tol * float(s.r.uniform(.15, .3))
    def azar(s, r): return tuple(int(r.integers(a, b + 1)) if e else float(r.uniform(a, b)) for a, b, e in s.ent)
    def _u(s, u):                                                 # mandos siempre dentro de su rango
        u = tuple(u) if isinstance(u, (tuple, list, np.ndarray)) else (u,)
        if len(u) != len(s.ent): raise ValueError('numero de mandos')
        return tuple(int(min(max(round(x), a), b)) if e else float(min(max(x, a), b)) for x, (a, b, e) in zip(u, s.ent))
    def _ruido(s, y):
        o = []
        for v, t in zip(y, s.sal):
            if t == 'real': o.append(float(v + s.q.normal(0, s.sig)))
            else: o.append(int(v) if s.q.random() > s.pf else abs(int(v) + (1 if s.q.random() < .5 else -1)))
        return tuple(o)
    def ver(s, z): return z                                       # lo que se ve al empezar
    def reset(s):
        s.n += 1; s.z = s.ini(s.q); y = s.ver(s.z)
        return tuple(float(v + s.q.normal(0, s.sig)) if t == 'real' and s.ruido0 else (float(v) if t == 'real' else int(v)) for v, t in zip(y, s.sal))
    ruido0 = True
    def limpio(s, u):
        y = s.ley(s.z, s._u(u), s.n)[1]
        return tuple(float(v) if t == 'real' else int(v) for v, t in zip(y, s.sal))
    def step(s, u):
        if s.z is None: s.z = s.ini(s.q)
        s.z, y = s.ley(s.z, s._u(u), s.n); s.n += 1; s.tras(); return s._ruido(y)
    def tras(s): pass
    # lo que usa el sabio: estado a partir de la primera salida y correccion con lo visto
    def desde(s, o): return tuple(o)
    def corrige(s, z, o): return z
    def apuesta(s, z, u): return s.ley(z, u, 10**9)[1]


class E01(Universo):                                              # tres depositos enteros con acciones condicionadas
    fam = 1; ent = [(0, 5, True)]; sal = ['entero'] * 3; M = 8
    def sortea(s, r): s.a, s.b, s.c = int(r.integers(1, 4)), int(r.integers(1, 4)), int(r.integers(2, 4)); s.p = r.permutation(6); s.o = r.permutation(3)
    def ini(s, r): return tuple(int(v) for v in r.integers(0, s.M + 1, 3))
    def ley(s, z, u, n):
        x, y, w = (z[i] for i in s.o); k = s.p[u[0]]; M = s.M
        if k == 0: x, w = min(x + s.a, M), max(w - 1, 0)
        elif k == 1: x, y = (x - s.c, min(y + s.b, M)) if x >= s.c else (x, max(y - 1, 0))
        elif k == 2: y, w = (y - 1, min(w + s.b, M)) if y > w else (min(y + s.c, M), w)
        elif k == 3: w, x = abs(x - y), max(x - 1, 0)
        elif k == 4: x, w = (w // 2, x // 2) if x + w > M else (min(x + w, M), w)
        else: x, y = y, x
        t = [0] * 3
        for i, v in zip(s.o, (x, y, w)): t[i] = int(v)
        return tuple(t), tuple(t)


class E02(Universo):                                              # aritmetica de reloj con dos esferas
    fam = 2; ent = [(0, 2, True), (0, 4, True)]; sal = ['entero'] * 2
    def sortea(s, r):
        s.P, s.Q = int(r.choice([7, 9, 11])), int(r.choice([5, 6, 8])); s.a, s.b, s.c, s.d = (int(v) for v in r.integers(1, 5, 4)); s.e = int(r.integers(2, 5)); s.p = r.permutation(3)
    def ini(s, r): return int(r.integers(s.P)), int(r.integers(s.Q))
    def ley(s, z, u, n):
        x, y = z; o, k = s.p[u[0]], u[1]
        if o == 0: x = (x + s.a * k + s.b) % s.P; y = (y + x) % s.Q
        elif o == 1: x, y = (s.e * x + k) % s.P, (y + s.d) % s.Q
        else: y = (y + s.c * x + k + 1) % s.Q; x = (x + y + 1) % s.P
        return (x, y), (x, y)


class E03(Universo):                                              # pendulo con motor y rozamiento
    fam = 3; ent = [(-3., 3., False)]; sal = ['real'] * 3
    def sortea(s, r): s.g, s.f, s.b, s.w = r.uniform(3, 6), r.uniform(.2, .6), r.uniform(.8, 1.6), r.uniform(.3, .5)
    def ini(s, r): return float(r.uniform(-2.5, 2.5)), float(r.uniform(-2, 2))
    def ver(s, z): return math.sin(z[0]), math.cos(z[0]), s.w * z[1]
    def ley(s, z, u, n):
        a, v = z
        for _ in range(8): v += .04 * (-s.g * math.sin(a) - s.f * v + s.b * u[0]); a += .04 * v
        return (a, v), s.ver((a, v))
    def desde(s, o): return math.atan2(o[0], o[1]), o[2] / s.w
    def corrige(s, z, o):
        d = (math.atan2(o[0], o[1]) - z[0] + math.pi) % (2 * math.pi) - math.pi; return z[0] + .3 * d, z[1] + .3 * (o[2] / s.w - z[1])


class E04(Universo):                                              # dos tanques que se vacian, con llave de paso
    fam = 4; ent = [(0., 1., False), (0, 2, True)]; sal = ['real'] * 2
    def sortea(s, r): s.k, s.c1, s.c2 = r.uniform(2.5, 4), r.uniform(.2, .5), r.uniform(.5, .9); s.v = r.permutation([0., r.uniform(.4, .7), r.uniform(1., 1.5)])
    def ini(s, r): return float(r.uniform(0, 5)), float(r.uniform(0, 5))
    def ley(s, z, u, n):
        a, b = z
        for _ in range(5):
            f = s.v[u[1]] * math.copysign(math.sqrt(abs(a - b)), a - b)
            a, b = max(a + .2 * (s.k * u[0] - s.c1 * math.sqrt(a) - f), 0.), max(b + .2 * (f - s.c2 * math.sqrt(b)), 0.)
        return (a, b), (a, b)
    def desde(s, o): return tuple(max(v, 0.) for v in o)
    def corrige(s, z, o): return tuple(max(a + .3 * (b - a), 0.) for a, b in zip(z, o))


class E05(Universo):                                              # seis elementos en red dispersa; el mando empuja uno
    fam = 5; ent = [(0, 5, True), (-2., 2., False)]; sal = ['real'] * 6
    def sortea(s, r):
        s.W = np.zeros((6, 6)); s.l = r.uniform(.55, .8)
        for i in range(6): s.W[i, r.choice([j for j in range(6) if j != i], 2, replace=False)] = r.choice([-1, 1], 2) * r.uniform(1.2, 2.2, 2)
    def ini(s, r): return tuple(float(v) for v in r.uniform(-1, 1, 6))
    def ley(s, z, u, n):
        x = np.array(z); h = s.W @ x; h[u[0]] += u[1]; x = (1 - s.l) * x + s.l * np.tanh(h); x = tuple(float(v) for v in x); return x, x
    def corrige(s, z, o): return tuple(a + .3 * (b - a) for a, b in zip(z, o))


class E06(Universo):                                              # botones cuyo efecto depende de un modo que no se ve
    fam = 6; ent = [(0, 3, True)]; sal = ['entero']
    def sortea(s, r): s.K = int(r.integers(2, 4)); s.A = int(r.integers(4)); s.t = np.array([r.permutation(np.arange(1, 6))[:4] for _ in range(3)])
    def ini(s, r): return int(r.integers(6)), 0, 0
    def ver(s, z): return (z[0],)
    def ley(s, z, u, n):
        L, m, c = z; b = u[0]
        if b == s.A:
            c += 1; L = (L + 1) % 6
            if c == s.K: c, m = 0, (m + 1) % 3
        else: L = (L + int(s.t[m][b])) % 6
        return (L, m, c), (L,)
    def desde(s, o): return o[0], 0, 0


class E07(Universo):                                              # temperatura con rele de histeresis y pared lenta ocultos
    fam = 7; ent = [(-1., 1., False)]; sal = ['real']
    def sortea(s, r): s.k, s.P, s.g, s.w, s.lo, s.hi = r.uniform(.2, .3), r.uniform(2.2, 3.), r.uniform(1., 1.8), r.uniform(.1, .2), r.uniform(2., 2.8), r.uniform(5., 6.)
    def ini(s, r): return float(r.uniform(1, 7)), 0, 3.
    def ver(s, z): return (z[0],)
    def ley(s, z, u, n):
        T, e, W = z; e = 1 if T < s.lo else 0 if T > s.hi else e
        T, W = T - s.k * T + .1 * (W - T) + s.P * e + s.g * u[0], W + s.w * (T - W); return (T, e, W), (T,)
    def desde(s, o): return o[0], 0, 3.
    def corrige(s, z, o):
        d = o[0] - z[0]; e = z[1]
        if abs(d) > s.P / 2: e = int(d > 0); z = (z[0] + math.copysign(s.P, d), e, z[2] + s.w * math.copysign(s.P, d)); d = o[0] - z[0]  # el rele no estaba como creia
        return z[0] + .3 * d, e, z[2]


class E08(Universo):                                              # formula real sin memoria
    fam = 8; ent = [(-2., 2., False), (0., 3., False), (0., 2., False)]; sal = ['real'] * 2; ruido0 = False
    def sortea(s, r): s.a, s.b, s.c, s.w, s.d = r.uniform(1, 2), r.uniform(.4, 1), r.uniform(.8, 1.5), r.uniform(1.5, 2.5), r.uniform(.6, 1.2)
    def ini(s, r): return ()
    def ver(s, z): return 0., 0.                                  # no hay entrada: no se dice nada
    def ley(s, z, u, n): return (), (s.a * u[0] * u[1] / (s.b + u[2]), s.c * math.sin(s.w * u[0]) + s.d * abs(u[1] - u[2]))
    def desde(s, o): return ()


class E09(Universo):                                              # regla entera sin memoria
    fam = 9; ent = [(0, 6, True)] * 4; sal = ['entero'] * 2; ruido0 = False
    def sortea(s, r): s.o = r.permutation(4); s.a, s.b, s.c = int(r.integers(1, 5)), int(r.integers(1, 5)), int(r.integers(1, 5))
    def ini(s, r): return ()
    def ver(s, z): return 0, 0
    def ley(s, z, u, n):
        i, j, k, l = (u[t] for t in s.o); return (), ((s.a * i + s.b * j + s.c * (k > l)) % 5, max(max(i, j) - min(k, l), 0))
    def desde(s, o): return ()


class E10(Universo):                                              # giro con mandos; a mitad cambia la ley para siempre
    fam = 10; ent = [(-1., 1., False)] * 2; sal = ['real'] * 2
    def sortea(s, r): s.N = int(r.integers(155, 186)); s.L = [(r.uniform(.4, .7), q * r.uniform(.5, .75), r.uniform(.8, 1.4), r.uniform(.8, 1.4), h * r.uniform(.3, .6)) for q, h in ((1, 1), (-1, -1))]
    def ini(s, r): return float(r.uniform(-2, 2)), float(r.uniform(-2, 2))
    def ley(s, z, u, n):
        i = n >= s.N; a, b, g, h, d = s.L[i]; p, q = (u[1], u[0]) if i else u; x, y = z
        z = a * x - b * y + g * p, b * x + a * y + h * q + d * x * p; return z, z
    def corrige(s, z, o): return tuple(a + .3 * (b - a) for a, b in zip(z, o))


class E11(Universo):                                              # azar puro: la respuesta buena es 'no lo se'
    fam = 11; ent = [(0, 3, True)]; sal = ['entero']
    def sortea(s, r): pass
    def ini(s, r): return int(r.integers(10)), int(r.integers(10))
    def ver(s, z): return (z[0],)
    def ley(s, z, u, n): return z, (z[1],)                        # z[1] ya esta sorteado: limpio y step coinciden
    def tras(s): s.z = s.z[1], int(s.q.integers(10))
    def _ruido(s, y): return y
    def desde(s, o): return ()
    def apuesta(s, z, u): return (4,)


class E12(Universo):                                              # cola con prioridades desconocidas (memoria sin limite)
    fam = 12; ent = [(0, 1, True), (1, 8, True)]; sal = ['entero']
    def sortea(s, r): s.p = r.permutation(9); s.m = int(r.integers(2))
    def ini(s, r): return ()
    def ver(s, z): return (0,)
    def ley(s, z, u, n):
        if u[0] == s.m: z = z + (u[1],); return z, (len(z),)
        if not z: return z, (0,)
        k = max(z, key=lambda v: s.p[v]); i = z.index(k); return z[:i] + z[i + 1:], (k,)
    def desde(s, o): return ()


UNIVERSOS = {'e%02d' % c.fam: c for c in (E01, E02, E03, E04, E05, E06, E07, E08, E09, E10, E11, E12)}


class Sabio:
    "conoce la ley y sus numeros; del mundo solo mira lo que ve la maquina"
    bits = 0.
    def __init__(s, u): s.w = u
    def inicia(s, o): return s.w.desde(o)
    def predice(s, z, u):
        y = s.w.apuesta(z, s.w._u(u)); return tuple(float(v) if t == 'real' else int(v) for v, t in zip(y, s.w.sal))
    def avanza(s, z, u, o): return s.w.corrige(s.w.ley(z, s.w._u(u), 10**9)[0], o) if s.w.fam != 11 else ()
    def logp(s, z, u, o):
        return max(-30., sum(-.5 * ((a - b) / s.w.sig)**2 - math.log(s.w.sig * 2.5066) if t == 'real' else math.log(1 - s.w.pf if a == b else s.w.pf / 2) for a, b, t in zip(o, s.predice(z, u), s.w.sal)))
    def texto(s): return 'sabio'
