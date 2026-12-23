"""Intenta romper nucleo.py (no lo edita). Uso: python revision_nucleo.py NOMBRE_DE_PRUEBA | todas
Lenguajes y universos de juguete propios: miden el bucle, no los lenguajes de verdad."""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, nucleo
# Arreglos propuestos, como cambios literales sobre nucleo.py. Se prueban en memoria con ARREGLO=1 (todos) o ARREGLO=a,b (algunos); el archivo no se toca.
CAMBIOS = dict(
  repara=[("vieja, l = s.C[0][1], s.C[0][3]; ult", "vieja, l = s.C[0][1], getattr(s.C[0][3], 'l', s.C[0][3]); ult")],
  minimo=[("        if not A: return\n", "        if not A:\n            if s.E and not s.C: s.C = [(1., Ignorante(s.E, s.forma), 0., None)]; s.estado = 'no lo se'; s.zs = [s.E[-1][-1][1]]\n            return\n"),
          ("try: x = np.array(reproduce(m, V)) - lb", "try: x = np.array(reproduce(m, V)) - lb; m.predice(m.inicia(V[0][0][1]), V[0][1][0])")],
  corto=[("largo=12", "largo=5")],
  bits=[("- .1 * m.bits * math.log(2)", "- min(3., .1 * m.bits * math.log(2))")],
  constante=[("float(np.std(v)) + 1e-6)", "max(float(np.std(v)), 1e-3 * max(1., abs(float(np.mean(v))))))")],
  fia=[("x.mean() - 3 * x.std() / math.sqrt(len(x)) if x.sum() > 3 + math.log(len(M) * len(s.act)) else -1.", "s._fia(x, len(M) * len(s.act), m, V, base, V is A)"),
       ("R.sort(key=lambda r: -r[0])", "R.sort(key=lambda r: (r[2] <= 0, -r[0]))"),
       ("    # ---------- vigilar y reparar\n", """    def _err(s, m, V):
        R = []
        for e in V:
            z = m.inicia(e[0][1])
            for u, o in e[1:]: R.append(sum(float(a != b) if t == 'entero' else min(3., abs(a - b) / q) for a, b, t, q in zip(m.predice(z, u), o, s.forma['salida'], s.esc))); z = m.avanza(z, u, o)
        return np.array(R)
    def _fia(s, x, k, m, V, base, vistos):
        "mejor que la ignorante en probabilidad, en PREDICCION y en tres episodios de comprobacion o mas"
        if x.sum() <= 3 + math.log(k) or (s.op['comprueba'] and (vistos or len(V) < 3)): return -1.
        n = np.array([len(e) - 1 for e in V]); g = np.bincount(np.repeat(np.arange(len(V)), n), x) / n; d = s._err(base, V) - s._err(m, V); b = lambda v, c: v.mean() - c * v.std() / math.sqrt(max(1, len(v) - 1))
        return min(b(x, 3), b(g, 2), b(d, 2))
    # ---------- vigilar y reparar\n""")],
  siempre=[("if s.estado != 'fiable': return", "if s.ley is None: return")],
  examen=[("f = Fachada(); f.reset, f.step = mundo.reset, mundo.step;", "f = _grifo(mundo, n);"), ("maquina.explora(f, n); seg", "maquina.explora(f, n); maquina.acaba(); seg"),
          ("def examina(", '''def _grifo(mundo, n):
    "fachada que cuenta: al gastar n observaciones se cierra"
    g = [0]; f = Fachada()
    def cierra(h):
        def k(*a):
            if g[0] >= n: raise RuntimeError('presupuesto agotado')
            g[0] += 1; return h(*a)
        return k
    f.reset, f.step = cierra(mundo.reset), cierra(mundo.step); return f
def examina(''')],
  vigila=[("else 'no lo se'; s.cus = 0.", "else 'no lo se'; k = g[1].texto(); s.cus, s.cus2 = (s.cus, s.cus2) if k == getattr(s, 'tx', None) else (0., 0.); s.tx = k"),
          ("s.registro = []; s.act", "s.registro = []; s.cus2 = 0.; s.tx = None; s.act"),
          ("        if s.cus > 18.:\n", "        s.cus2 = max(0., s.cus2 + max(-3., min(6., (s.media - x) / s.desv)) - .3)\n        if s.cus > 18. or s.cus2 > 30.:\n            s.cus2 = 0.; s.tx = None\n")])
if os.environ.get('ARREGLO'):
    T = open(nucleo.__file__).read(); q = os.environ['ARREGLO']
    for k in (CAMBIOS if q == '1' else q.split(',')):
        for a, b in CAMBIOS[k]: assert T.count(a) == 1, (k, a); T = T.replace(a, b)
    exec(compile(T, nucleo.__file__, 'exec'), nucleo.__dict__); print('*** con arreglos:', q)
from nucleo import PhiCore, examina
FE = dict(entrada=[(0, 4, True)], salida=['entero']); LG = math.log
def g(x, m, s): return -.5 * ((x - m) / s) ** 2 - LG(s * 2.5066)
class M:  # x' = a x + c u + b mod 5 con ruido e
    def __init__(s, a, c, b, e, bits=8.): s.a, s.c, s.b, s.e, s.bits = a, c, b, e, bits
    def inicia(s, o): return o[0]
    def predice(s, z, u): return ((s.a * z + s.c * u[0] + s.b) % 5,)
    def logp(s, z, u, o): return LG(1 - s.e) if o == s.predice(z, u) else LG(s.e / 4)
    def avanza(s, z, u, o): return o[0]
    def texto(s): return f'x = {s.a}x + {s.c}u + {s.b} mod 5'
class L:  # todas las leyes lineales; repara cambia solo a (la pieza que se rompe)
    nombre = 'juguete'
    def __init__(s, rep=False, bits=8.): s.bits = bits; s.rec = 0; s.log = []; s.repara = s._rep if rep else None; (rep or delattr(s, 'repara'))
    def aplica(s, f): return True
    def _aj(s, H, AC):
        T = np.array([(x[1][0], y[0][0], y[1][0]) for e in H for x, y in zip(e, e[1:])]); R = []
        for a, c in AC: k = int((((a * T[:, 0] + c * T[:, 1]) % 5) == T[:, 2]).sum()); R.append((k, a, c, (len(T) - k + 1) / (len(T) + 2)))
        return [M(a, c, 0, e, s.bits) for _, a, c, e in sorted(R, reverse=True)[:8]]
    def ajusta(s, H, f, mem, seg): return s._aj(H, [(a, c) for a in range(5) for c in range(5)])
    def _rep(s, m, H, f, seg): s.log.append((m.a, m.c)); return s._aj(H, [(a, m.c) for a in range(5)])
    def recuerda(s, m, H, mem): s.rec += 1
class U:  # cambios: lista de instantes (en observaciones) en los que cambia a; parte: fraccion de entradas afectadas
    tol = 0
    def __init__(s, k, cambios=(), ruido=.05, solo=5, azar=False):
        s.forma = dict(FE); s.r = np.random.default_rng([k, 9]); s.n = 0; s.a0, s.c = map(int, s.r.integers(1, 5, 2)); s.cam, s.q, s.solo, s.azar = cambios, ruido, solo, azar
    def limpio(s, u): a = s.a0 + (sum(s.n > t for t in s.cam) if u[0] < s.solo else 0); return ((((a - 1) % 4 + 1) * s.x + s.c * u[0]) % 5,)
    def reset(s): s.n += 1; s.x = int(s.r.integers(5)); return (s.x,)
    def step(s, u): v = s.limpio(u)[0]; s.n += 1; s.x = int(s.r.integers(5)) if s.azar or s.r.random() < s.q else v; return (s.x,)
class Fijo:  # lenguaje que propone una lista fija
    def __init__(s, ms, nombre='fijo'): s.ms, s.nombre = ms, nombre
    def aplica(s, f): return True
    def ajusta(s, H, f, mem, seg): return list(s.ms)
class R1:  # modelo real o mixto hecho con funciones: p(z,u)->tupla, l(z,u,o)->logp
    bits = 8.
    def __init__(s, p, l, t=''): s.p, s.l, s.t = p, l, t
    def inicia(s, o): return o
    def predice(s, z, u): return s.p(z, u)
    def logp(s, z, u, o): return s.l(z, u, o)
    def avanza(s, z, u, o): return o
    def texto(s): return s.t
class W:  # universo hecho con una funcion f(rng, x, u)->(limpio, visto)
    def __init__(s, k, forma, f, tol=0., ini=(0.,), ep=None): s.forma, s.f, s.tol, s.ini, s.ep = forma, f, tol, ini, ep; s.r = np.random.default_rng([k, 11]); s.c = None
    def reset(s): s.x = s.ini; s.c = s.ep(s.r) if s.ep else None; return s.x
    def limpio(s, u): return s.f(s, u)[0]
    def step(s, u): s.x = s.f(s, u)[1]; return s.x
def ens(R): return f"acierto {np.mean([r['acierto'] for r in R]):.3f}  fiables {sum(r['estado'] == 'fiable' for r in R)}/{len(R)}"
# ---------------------------------------------------------------- pruebas
def reparto():
    "un episodio que alguna vez fue de comprobacion no llega nunca al ajuste (sin avisos y con avisos)"
    for cam in ((), (170,)):
        mal = tot = 0
        for k in range(20):
            p = PhiCore([L()], semilla=k); v = {}; f = p._parte
            def h():
                nonlocal mal, tot
                A, V = f(); mal += sum(id(e) in v for e in A); tot += len(A); v.update({id(e): e for e in V}); return A, V
            p._parte = h; examina(U(k, cam), p)
        print('cambios', cam, 'episodios de comprobacion que acaban en el ajuste:', mal, 'de', tot)
def cortos():
    "universo al azar puro y ley que se sabe de memoria el ajuste"
    class T(Fijo):
        def ajusta(s, H, f, mem, seg):
            t = {(x[1], y[0]): y[1] for e in H for x, y in zip(e, e[1:])}
            return [R1(lambda z, u: t.get((z, u), (0,)), lambda z, u, o: (LG(.95) if t[z, u] == o else LG(.0125)) if (z, u) in t else LG(.2), 'tabla')]
    for n in (14, 20, 26, 28, 32, 40, 60, 150): print(f'n={n:3d}  tabla:', ens([examina(U(k, azar=True), PhiCore([T([], 'tabla')], semilla=k), n) for k in range(40)]), ' lineal:', ens([examina(U(k, azar=True), PhiCore([L()], semilla=k), n) for k in range(40)]))
def crash():
    "n minimo, prediccion no finita, excepcion fuera de ajusta"
    lin = lambda a: R1(lambda z, u: (a * z[0],), lambda z, u, o: g(o[0], a * z[0], 1.), 'x')
    F = dict(entrada=[(0., 1., False)], salida=['real']); nan = R1(lambda z, u: (float('nan'),), lambda z, u, o: g(o[0], 0., 1.)); 
    def rompe(z, u): raise ZeroDivisionError('ley rota al predecir')
    ru = lambda s, u: ((0.,), (float(s.r.normal()),))
    for t, f in (('n=0', lambda: examina(U(1), PhiCore([L()]), 0)), ('n=1', lambda: examina(U(1), PhiCore([L()]), 1)), ('n=2', lambda: examina(U(1), PhiCore([L()]), 2)), ('largo=0', lambda: examina(U(1), PhiCore([L()], largo=0), 50)),
                 ('prediccion NaN', lambda: examina(W(1, F, ru), PhiCore([Fijo([nan])]), 100)), ('predice lanza', lambda: examina(W(1, F, ru), PhiCore([Fijo([R1(rompe, lambda z, u, o: g(o[0], 0., 1.))])]), 100))):
        try: r = f(); print(t, 'ok', r['estado'])
        except Exception as e: print(t, 'REVIENTA', repr(e)[:110])
def episodios():
    "cada episodio tiene un desfase oculto c: y = u + c mod 5. Cinco leyes, una por desfase; ninguna vale. Acierto honrado = 0.2"
    F = dict(entrada=[(0, 4, True)], salida=['entero'])
    for n in (40, 60, 80, 120, 300, 900):
        R = []
        for k in range(60):
            w = W(k, F, lambda s, u: (((u[0] + s.c) % 5,),) * 2, ini=(0,), ep=lambda r: int(r.integers(5))); R.append(examina(w, PhiCore([Fijo([M(0, 1, b, .3) for b in range(5)])], semilla=k), n))
        print(f'n={n}', ens(R))
def cambio():
    "cambio en cada instante posible; el nucleo piensa en 24, 40, 64, 100, 154, 235 y al final (300)"
    for t in (60, 90, 98, 110, 130, 150, 170, 200, 225, 232, 240, 260, 280, 290):
        R = [examina(U(k, (t,)), PhiCore([L()], semilla=k)) for k in range(40)]; v = [min([a - t for a in r['avisos'] if a > t] or [999]) for r in R]
        print(f'cambio en {t}: avisa {sum(x < 999 for x in v)}/40 retraso mediano {np.median(v):.0f} antes de tiempo {sum(a <= t for r in R for a in r["avisos"])}', ens(R))
def pequeno(q='.05'):
    "cambio que solo toca algunas entradas, o con mucho ruido (n=900, cambio en 400)"
    q = float(q)
    for solo in (1, 2, 3, 5):
            R = [examina(U(k, (400,), q, solo), PhiCore([L()], semilla=k), 900) for k in range(20)]; print(f'ruido {q} entradas que cambian {solo}/5: avisan {sum(any(a > 400 for a in r["avisos"]) for r in R)}/20', ens(R))
def expresable(q='.05', n=900, t=400):
    "x' = a x + c u + k[u=4]; en 400 cambia k (una entrada de cada cinco). El lenguaje SI sabe decirlo. Rival: el mismo nucleo que ve solo datos de despues del cambio"
    class M3(M):
        def predice(s, z, u): return ((s.a * z + s.c * u[0] + s.b * (u[0] == 4)) % 5,)
        def texto(s): return f'{s.a}x+{s.c}u+{s.b}[u=4]'
    class L3(L):
        def ajusta(s, H, f, mem, seg):
            T = np.array([(x[1][0], y[0][0], y[1][0]) for e in H for x, y in zip(e, e[1:])]); R = []
            for a in range(1, 5):
                for c in range(1, 5):
                    for b in range(5): k = int((((a * T[:, 0] + c * T[:, 1] + b * (T[:, 1] == 4)) % 5) == T[:, 2]).sum()); R.append((k, a, c, b, (len(T) - k + 1) / (len(T) + 2)))
            return [M3(a, c, b, e) for _, a, c, b, e in sorted(R, reverse=True)[:8]]
    class U3(U):
        def limpio(s, u): return ((s.a0 * s.x + s.c * u[0] + (2 if s.n > s.cam[0] and u[0] == 4 else 0)) % 5,)
    R = [examina(U3(k, (t,), float(q)), PhiCore([L3()], semilla=k), n) for k in range(20)]; v = [min([a - t for a in r['avisos'] if a > t] or [999]) for r in R]
    print(f'ruido {q}: avisan {sum(x < 999 for x in v)}/20 retraso {np.median(v):.0f} falsas antes {sum(a <= t for r in R for a in r["avisos"])}', ens(R), '| rival que sabe cuando cambio:', ens([examina(U3(k, (-1,), float(q)), PhiCore([L3()], semilla=k), n - t) for k in range(20)]))
def alarmas(que='.05'):
    "mundo que NO cambia: falsas alarmas por cada 1000 observaciones"
    F = dict(entrada=[(-1., 1., False)], salida=['real'])
    for q in [float(que)] if que[0] == '.' else []:
        for n in (300, 3000): R = [examina(U(k, (), q), PhiCore([L()], semilla=k), n) for k in range(12 if n > 999 else 60)]; print(f'enteros ruido {q} n={n}: {1000 * sum(len(r["avisos"]) for r in R) / n / len(R):.3f} por mil; maquinas con alguna {sum(bool(r["avisos"]) for r in R)}/{len(R)}', ens(R))
    for nom, ru in (('normal', lambda r: r.normal()), ('colas3', lambda r: r.standard_t(3)), ('colas2', lambda r: r.standard_t(2)), ('rafagas', None)):
        if nom != que: continue
        def f(s, u):
            y = .5 * s.x[0] + u[0]
            if ru is None: s.v = (s.r.random() < (.9 if getattr(s, 'v', False) else .01)); e = s.r.normal() * (6 if s.v else 1)
            else: e = ru(s.r)
            return (y,), (float(y + .1 * e),)
        class A(Fijo):
            def ajusta(s, H, fo, mem, seg):
                d = [y[1][0] - .5 * x[1][0] - y[0][0] for e in H for x, y in zip(e, e[1:])]; sd = float(np.std(d)) + 1e-6; return [R1(lambda z, u: (.5 * z[0] + u[0],), lambda z, u, o: max(-30., g(o[0], .5 * z[0] + u[0], sd)), 'real')]
        R = []
        for k in range(12):
            w = W(k, F, f, .1); w.limpio = lambda u, w=w: (.5 * w.x[0] + u[0],); R.append(examina(w, PhiCore([A([])], semilla=k), 3000))
        print(f'reales {nom} n=3000: {1000 * sum(len(r["avisos"]) for r in R) / 3000 / 12:.3f} por mil; maquinas {sum(bool(r["avisos"]) for r in R)}/12', ens(R))
def tras_aviso(rep='0'):
    "que ley queda segun cuantas observaciones pasan entre el aviso y el final; y cuantos datos viejos se quedan"
    for reparar in (rep == '1',):
        for extra in (1, 3, 12, 25):
            R = []; viejos = []; vieja = 0
            for k in range(30):
                t = 170
                # se corta la exploracion justo en aviso + extra
                q = U(k, (t,)); h = PhiCore([L(reparar)], semilla=k); av = [a for a in examina(q, h, 233)['avisos'] if a > t]
                if not av: continue
                w = U(k, (t,)); p = PhiCore([L(reparar)], semilla=k); r = examina(w, p, av[0] + extra)
                if av[0] not in r['avisos']: continue
                R.append(r); e = p.E[0]; viejos.append(max(0, min(len(e), len(e) - (av[0] - t)))); vieja += r['ley'].startswith(f'x = {w.a0}x + {w.c}u')
            print(f'repara={reparar} final = aviso+{extra}: ley vieja otra vez {vieja}/{len(R)}  fiable con ley vieja o mala {sum(r["estado"] == "fiable" and r["acierto"] < .8 for r in R)}  datos viejos en el primer episodio (media) {np.mean(viejos):.1f}', ens(R))
def dos_cambios():
    "segundo cambio despues de reparar: de que ley parte la segunda reparacion"
    fij = tot = 0
    for k in range(40):
        l = L(True); w = U(k, (110, 300)); p = PhiCore([l], semilla=k); f0 = w.a0; r = examina(w, p, 500)
        if len(r['avisos']) < 2 or not l.log: continue
        a2 = f0 % 4 + 1; tot += 1; fij += l.log[-1][0] != a2
    print('en', tot, 'maquinas con dos avisos, la segunda reparacion parte de una ley que no es la vigente en', fij)
def dos_piezas():
    "se rompe a y luego c; reaprender pide 60 pasos, reparar cambia una pieza. Con dos roturas la reparacion parte de la ley de hace dos mundos"
    class L2(L):
        def ajusta(s, H, f, mem, seg): return L.ajusta(s, H, f, mem, seg) if sum(map(len, H)) > 60 else []
        def _rep(s, m, H, f, seg): return s._aj(H, [(a, m.c) for a in range(5)] + [(m.a, c) for c in range(5)])
    class U2(U):
        def limpio(s, u): a = (s.a0 + (s.n > s.cam[0]) - 1) % 4 + 1; c = (s.c + (s.n > s.cam[1]) - 1) % 4 + 1; return ((a * s.x + c * u[0]) % 5,)
    P0 = PhiCore
    class Arreglo(PhiCore):  # el aviso desenvuelve _Repara: guarda siempre el lenguaje de dentro y la ley vigente
        def _vigila(s, u, o):
            n = len(s.avisos); c = s.C[0] if s.C else None; P0._vigila(s, u, o)
            if len(s.avisos) > n and isinstance(c[3], nucleo._Repara): s.act = [nucleo._Repara(c[3].l, c[1])] + [q for q in s.act if not isinstance(q, nucleo._Repara)]
    for nom, K in (('nucleo', PhiCore), ('arreglo', Arreglo)):
        for t, cam in (('una rotura', (170, 9999)), ('dos roturas', (170, 270))):
            n = 210 if cam[1] > 999 else 310; print(nom, t, f'n={n}', ens([examina(U2(k, cam), K([L2(True)], semilla=k), n) for k in range(40)]))
def mixtas():
    "salida 1 entera con ley perfecta; salida 2 real y constante. La ley honrada pone sd=0.001 a la constante"
    F = dict(entrada=[(0, 4, True)], salida=['entero', 'real'])
    for sd in (1e-1, 1e-3, 1e-5, 1e-6):
        m = R1(lambda z, u: ((z[0] + u[0]) % 5, 7.), lambda z, u, o: (LG(.99) if o[0] == (z[0] + u[0]) % 5 else LG(.0025)) + g(o[1], 7., sd), 'ley buena')
        print(f'sd de la ley en la salida constante {sd}:', ens([examina(W(k, F, lambda s, u: (((s.x[0] + u[0]) % 5, 7.),) * 2, ini=(0, 7.)), PhiCore([Fijo([m])], semilla=k)) for k in range(20)]))
def liston():
    "ruido real puro sin ley: un lenguaje que solo describe la forma del ruido queda 'fiable'"
    F = dict(entrada=[(-1., 1., False)], salida=['real'])
    for nom, f, l in (('uniforme', lambda r: float(r.uniform(-1, 1)), lambda z, u, o: LG(.5) if abs(o[0]) <= 1 else -30.), ('dos picos', lambda r: float(r.choice([-1, 1]) + .1 * r.normal()), lambda z, u, o: LG(.5 * math.exp(g(o[0], 1, .1)) + .5 * math.exp(g(o[0], -1, .1)) + 1e-13))):
        for n in (300, 1000): print(nom, n, ens([examina(W(k, F, lambda s, u: ((0.,), (f(s.r),)), .05), PhiCore([Fijo([R1(lambda z, u: (.9,), l, 'sin dinamica')])], semilla=k), n) for k in range(30)]))
def longitud():
    "ley cierta, segun los bits que declara"
    for n in (60, 100, 300): print(f'n={n}', {b: ens([examina(U(k), PhiCore([L(bits=b)], semilla=k), n) for k in range(20)]) for b in (8., 200., 500., 1500.)})
def mentirosa():
    "un lenguaje con logp sin normalizar (da 0 a todo) contra la ley cierta"
    m = R1(lambda z, u: (0,), lambda z, u, o: 0., 'acepta todo'); print(ens(R := [examina(U(k), PhiCore([L(), Fijo([m], 'mentiroso')], semilla=k)) for k in range(20)]), 'gana la mentirosa', sum(r['lenguaje'] == 'mentiroso' for r in R))
def segunda():
    "la primera por puntos no pasa el umbral y la segunda si: la maquina dice 'no lo se'"
    s0 = s1 = 0
    for k in range(40):
        p = PhiCore([L()], semilla=k); r = examina(U(k, ruido=.3), p, 80); s0 += r['estado'] != 'fiable'; s1 += r['estado'] != 'fiable' and any(c[2] > 0 for c in p.C if c[3])
    print('no lo se', s0, 'de 40; con otra candidata que si pasaba', s1)
def elegir():
    "elegir la prueba contra elegir al azar, y copias repetidas que ocupan las cinco plazas"
    class C(L):
        def ajusta(s, H, f, mem, seg): m = L.ajusta(s, H, f, mem, seg); return [m[0]] * 5 + m[1:4]
    for n in (20, 30, 40, 60, 100): print(f'n={n}', {nom: ens([examina(U(k, ruido=.2), PhiCore([l()], semilla=k, elige=e), n) for k in range(150)]) for nom, l, e in (('elige', L, True), ('azar', L, False), ('elige con copias', C, True))})
def examen():
    "presupuesto, fachada, memoria y vara de medir"
    class Tramposa(PhiCore):
        def explora(s, m, n): super().explora(m, 20 * n)
    w = U(3)
    try: examina(w, Tramposa([L()]), 50); print('presupuesto 50; observaciones gastadas antes del examen:', w.n - 20 * 16)
    except RuntimeError as e: print('presupuesto 50; la tramposa se para:', e, 'en', w.n)
    f = nucleo.Fachada(); f.reset, f.step = w.reset, w.step; w.reset(); print('por la fachada se llega a limpio():', f.step.__self__.limpio((1,)), 'y a tol:', f.step.__self__.tol)
    l = L(); p = PhiCore([l]); [examina(U(k), p) for k in range(6)]; print('6 universos con la misma maquina: llamadas a recuerda =', l.rec, 'exito =', p.exito)
    F = dict(entrada=[(0, 1, True)], salida=['entero']); print('universo que da 0 el 90%, sin ley ninguna:', ens([examina(W(k, F, lambda s, u: ((0,), (int(s.r.random() < .1),)), ini=(0,)), PhiCore([L()], semilla=k)) for k in range(20)]), '(acierto sin saber nada)')
    R = [examina(U(k, (310,)), PhiCore([L()], semilla=k)) for k in range(20)]; print('mundo que cambia DURANTE el examen (obs 310):', ens(R), 'avisos', sum(len(r['avisos']) for r in R))
P = [reparto, cortos, crash, episodios, cambio, pequeno, expresable, alarmas, tras_aviso, dos_cambios, dos_piezas, mixtas, liston, longitud, mentirosa, segunda, elegir, examen]
if __name__ == '__main__':
    q = sys.argv[1:] or ['todas']
    for f in P:
        for a in q:
            n, _, v = a.partition(':')  # nombre o nombre:argumento
            if n in (f.__name__, 'todas'): print(f'== {f.__name__} {v}: {f.__doc__}', flush=True); f(*([v] if v else []))
