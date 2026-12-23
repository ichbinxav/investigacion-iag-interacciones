"""Prueba de planifica.py. Uso: planifica_prueba.py mundo episodios manera seg_por_paso ; manera: azar voraz disparo plan plan_sincorregir. pasos: el que no llega cuenta el maximo
     raros 1 - 0 ; dudalab|dudacarro episodios duda|noduda seg ; maquina|maquinareal episodios azar|completa|noaprende|noduda|pelado seg observaciones [sinvigila] ; mantener episodios nada|LQR|voraz|plan|plan_sincorregir seg empuje*100
Rivales: azar, voraz (un paso, misma ley), disparo (miles de planes al azar con el mismo tiempo por paso y replanificando) y optimo cuando se puede calcular."""
import sys, os, math, time, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, planifica as P, nucleo
from collections import deque
class Ley:
    "modelo del contrato hecho con una funcion f(estado,u) -> (salida, estado). ve=True: el estado es la salida anterior"
    bits = 20.
    def __init__(s, f, z0, ve=True, e=1e-4, sd=None, n=50): s.f, s.z0, s.ve, s.e, s.sd, s.n = f, z0, ve, e, sd, n
    def inicia(s, o): return s.z0(o)
    def predice(s, z, u): return s.f(z, u)[0]
    def avanza(s, z, u, o): return o if s.ve else s.f(z, u)[1]
    def logp(s, z, u, o):
        p = s.predice(z, u)
        if s.sd is None: return math.log(1 - s.e) if p == tuple(o) else math.log(s.e / s.n)
        return sum(max(-30., -.5 * ((a - b) / s.sd) ** 2 - math.log(s.sd * 2.5066)) for a, b in zip(p, o))
    def texto(s): return 'dada'
class Mundo:
    "f: la dinamica de verdad. resbala: probabilidad de que mande una entrada al azar. sd: ruido en la salida real. ruido_z: el ruido entra en el estado"
    def __init__(s, forma, f, z0, k, ve=True, resbala=0., sd=0.): s.forma, s.f, s.z0, s.ve, s.p, s.sd = forma, f, z0, ve, resbala, sd; s.r = np.random.default_rng([k, 3])
    def reset(s): s.z, o = s.z0(s.r); return o
    def step(s, u):
        if s.r.random() < s.p: u = tuple(int(s.r.integers(a, b + 1)) for a, b, _ in s.forma['entrada'])
        o, s.z = s.f(s.z, u)
        if s.sd: o = tuple(float(x + s.sd * s.r.normal()) for x in o); s.z = o if s.ve else s.z
        return o
# ---------- mundos enteros
MOV = [(0, 1), (1, 0), (0, -1), (-1, 0)]
def laberinto(k, resbala=0., n=9, fallos=0., intento=0):
    r = np.random.default_rng([k, 1, intento])
    def abierto(M): return lambda z, u: (lambda q: (q, q))(tuple(z) if (z[0], z[1], u[0]) in M else (z[0] + MOV[u[0]][0], z[1] + MOV[u[0]][1]))
    M = {(x, y, d) for x in range(n) for y in range(n) for d in range(4) if not (0 <= x + MOV[d][0] < n and 0 <= y + MOV[d][1] < n)}; borde = set(M)
    for x in range(n):
        for y in range(n):
            for d in (0, 1):
                if r.random() < .33: M.add((x, y, d)); M.add((x + MOV[d][0], y + MOV[d][1], d + 2))
    f = abierto(M); forma = dict(entrada=[(0, 3, True)], salida=['entero'] * 2); C = [(x, y) for x in range(n) for y in range(n)]; U = [(i,) for i in range(4)]
    ini = C[int(r.integers(len(C)))]; D = distancias(f, ini, U)
    if len(D) < .7 * n * n: return laberinto(k, resbala, n, fallos, intento + 1)          # salida encerrada: otro
    lejos = max(D, key=lambda q: (D[q], q)); meta = lambda o: abs(o[0] - lejos[0]) + abs(o[1] - lejos[1])
    M2 = {m for m in M if m in borde or r.random() > fallos}                   # la ley con errores no conoce una parte de los muros
    return dict(mundo=lambda q: Mundo(forma, f, lambda _: (ini, ini), [k, q], resbala=resbala), ley=Ley(abierto(M2), lambda o: o, e=max(1e-4, .75 * resbala), n=3), meta=meta, tope=120, opt=lambda: valor(f, ini, lejos, C, U, resbala))
def distancias(f, ini, U):
    D = {ini: 0}; q = deque([ini])
    while q:
        z = q.popleft()
        for u in U:
            y = f(z, u)[1]
            if y not in D: D[y] = D[z] + 1; q.append(y)
    return D
def valor(f, ini, fin, C, U, p):
    "pasos esperados de la mejor politica posible"
    S = [[f(c, u)[1] for u in U] for c in distancias(f, ini, U)]; C = list(distancias(f, ini, U)); I = {c: i for i, c in enumerate(C)}; N = np.array([[I[y] for y in s] for s in S]); V = np.zeros(len(C))
    for _ in range(3000): Q = V[N]; V = 1 + (1 - p) * Q.min(1) + p * Q.mean(1); V[I[fin]] = 0
    return float(V[I[ini]])
def cerradura(k, base=4, largo=6):
    "solo se ve abierto o cerrado; un fallo vuelve al principio. El voraz va a ciegas"
    c = [int(x) for x in np.random.default_rng([k, 2]).integers(base, size=largo)]
    def f(z, u): y = z if z == largo else z + 1 if u[0] == c[z] else 0; return (int(y == largo),), y
    forma = dict(entrada=[(0, base - 1, True)], salida=['entero']); return dict(mundo=lambda q: Mundo(forma, f, lambda _: (0, (0,)), q, ve=False), ley=Ley(f, lambda o: 0, ve=False, n=1), meta=lambda o: 1 - o[0], tope=120, opt=lambda: largo)
def ocho(k):
    "puzle de 8 piezas, 181440 estados"
    fin = (1, 2, 3, 4, 5, 6, 7, 8, 0)
    def f(z, u):
        i = z.index(0); x, y = i % 3 + MOV[u[0]][0], i // 3 + MOV[u[0]][1]
        if not (0 <= x < 3 and 0 <= y < 3): return z, z
        j = 3 * y + x; q = list(z); q[i], q[j] = q[j], 0; q = tuple(q); return q, q
    r = np.random.default_rng([k, 4]); z = fin
    for _ in range(400): z = f(z, (int(r.integers(4)),))[1]
    ini = z; forma = dict(entrada=[(0, 3, True)], salida=['entero'] * 9)
    def meta(o): return sum(abs(i % 3 - (v - 1) % 3) + abs(i // 3 - (v - 1) // 3) for i, v in enumerate(o) if v)
    def opt():
        A, B = {ini: 0}, {fin: 0}; a, b = [ini], [fin]; n = 0          # anchura por los dos lados
        while True:
            if ini == fin: return 0
            n += 1; X, F, O = (A, a, B) if len(a) <= len(b) else (B, b, A); G = []
            for z in F:
                for u in range(4):
                    y = f(z, (u,))[1]
                    if y in O: return n
                    if y not in X: X[y] = n; G.append(y)
            if X is A: a = G
            else: b = G
    return dict(mundo=lambda q: Mundo(forma, f, lambda _: (ini, ini), q), ley=Ley(f, lambda o: o), meta=meta, tope=120, opt=opt)
def registros(k, m=60):
    "4 contadores modulo 60 (13 millones de estados) y 6 ordenes que los mezclan"
    r = np.random.default_rng([k, 5]); A = [np.eye(4, dtype=int) for _ in range(6)]; B = [r.integers(-3, 4, 4) for _ in range(6)]
    for a in A[:3]: i, j = r.choice(4, 2, replace=False); a[i, j] = 1
    A = [[list(map(int, x)) for x in a] for a in A]; B = [list(map(int, b)) for b in B]
    def f(z, u): a, b = A[u[0]], B[u[0]]; q = tuple((sum(x * y for x, y in zip(w, z)) + c) % m for w, c in zip(a, b)); return q, q
    ini = tuple(int(x) for x in r.integers(m, size=4)); z = ini
    for _ in range(14): z = f(z, (int(r.integers(6)),))[1]
    fin = z; forma = dict(entrada=[(0, 5, True)], salida=['entero'] * 4); return dict(mundo=lambda q: Mundo(forma, f, lambda _: (ini, ini), q), ley=Ley(f, lambda o: o), meta=lambda o: sum(min((a - b) % m, (b - a) % m) for a, b in zip(o, fin)), tope=60, opt=None)
# ---------- mundos reales
def carro(k, err=0., sd=0., empuje=0.):
    "posicion y velocidad: llegar a 3 y parado"
    def h(g, e): return lambda z, u: (lambda q: (q, q))((z[0] + .2 * z[1], z[1] + .2 * g * (u[0] + e)))
    forma = dict(entrada=[(-1., 1., False)], salida=['real'] * 2)
    def opt():
        from scipy.optimize import linprog
        for T in range(1, 80):                      # el menor numero de pasos con el que existe un plan (programacion lineal)
            A = np.array([[.04 * (T - 1 - i) for i in range(T)], [.2] * T]); b = np.array([3., 0.]) - np.array([.04 * empuje * sum(range(T)), .2 * empuje * T])
            if linprog(np.zeros(T), np.vstack([A, -A]), np.concatenate([b + .1, .1 - b]), bounds=[(-1, 1)] * T).status == 0: return T
    return dict(mundo=lambda q: Mundo(forma, h(1., empuje), lambda _: ((0., 0.), (0., 0.)), [k, q], sd=sd), ley=Ley(h(1. + err, 0.), lambda o: o, sd=max(sd, .01)), meta=lambda o: max(0., abs(o[0] - 3) - .1) + max(0., abs(o[1]) - .1), tope=80, opt=opt)
def cuesta(k):
    "coche sin fuerza en un valle: hay que alejarse de la meta para llegar"
    x0 = float(np.random.default_rng([k, 6]).uniform(-.6, -.4))
    def f(z, u): v = min(.07, max(-.07, z[1] + .001 * u[0] - .0025 * math.cos(3 * z[0]))); x = min(.6, max(-1.2, z[0] + v)); v = 0. if x == -1.2 else v; return (x,), (x, v)
    def opt():                                       # referencia, no optimo exacto: programacion dinamica en rejilla fina y se ejecuta de verdad
        X, V = np.linspace(-1.2, .6, 361), np.linspace(-.07, .07, 281); G, W = np.meshgrid(X, V, indexing='ij'); Q = []
        from scipy.ndimage import map_coordinates as mc
        for u in (-1., 0., 1.): v = np.clip(W + .001 * u - .0025 * np.cos(3 * G), -.07, .07); x = np.clip(G + v, -1.2, .6); Q.append((x, np.where(x <= -1.2, 0, v)))
        J = np.full(G.shape, 200.); at = lambda x, v: mc(J, [(np.asarray(x) + 1.2) / .005, (np.asarray(v) + .07) / .0005], order=1, mode='nearest')
        for _ in range(220): J = np.where(G >= .5, 0, 1 + np.min([at(x, v) for x, v in Q], 0))
        z = (x0, 0.); n = 0
        while z[0] < .5 and n < 200:
            c = [f(z, (u,))[1] for u in (-1., 0., 1.)]; z = c[int(np.argmin([at([a], [b])[0] for a, b in c]))]; n += 1
        return n
    forma = dict(entrada=[(-1., 1., False)], salida=['real']); return dict(mundo=lambda q: Mundo(forma, f, lambda _: ((x0, 0.), (x0,)), q, ve=False), ley=Ley(f, lambda o: (o[0], 0.), ve=False, sd=.001), meta=lambda o: max(0., .5 - o[0]), tope=200, opt=opt)
def mandos(k):
    "sin memoria: 4 mandos reales y uno entero; acertar dos numeros a la vez"
    r = np.random.default_rng([k, 7]); w = r.normal(size=(2, 4)); s = r.uniform(.5, 1.5, (2, 7))
    def g(u): return tuple(float(math.tanh(w[i] @ u[:4]) * s[i, u[4]] + .3 * math.sin(3 * u[0] * u[1])) for i in range(2))
    T = g(tuple(r.uniform(-1, 1, 4)) + (int(r.integers(7)),)); f = lambda z, u: (g(u), 0); forma = dict(entrada=[(-1., 1., False)] * 4 + [(0, 6, True)], salida=['real'] * 2)
    return dict(mundo=lambda q: Mundo(forma, f, lambda _: (0, (0., 0.)), q, ve=False), ley=Ley(f, lambda o: 0, ve=False, sd=.01), meta=lambda o: max(0., max(abs(a - b) for a, b in zip(o, T)) - .01), tope=40, opt=lambda: 1)
# ---------- maneras de elegir
def corre(c, manera, q, seg, **kw):
    m = c['mundo'](q); f = m.forma; r = np.random.default_rng([q, 8])
    if manera == 'plan': d = P.actua(m, kw.pop('maquina', c['ley']), c['meta'], c['tope'], seg, semilla=q, **kw); return d['conseguido'], d['pasos']
    sim = P.Sim(c['ley'], f, c['meta'], False); o = m.reset(); z = c['ley'].inicia(o); U, todas = P._entradas(f, r)
    for t in range(c['tope']):
        if manera == 'azar': u = P._azar(r, f)
        elif manera == 'voraz': X = U if todas else [P._azar(r, f) for _ in range(300)] + U; u = min((sim.paso(z, x)[2], r.random(), x) for x in X)[2]
        else:
            fin = P.reloj() + seg; b = (1e18, None)
            while P.reloj() < fin: p = [P._azar(r, f) for _ in range(min(25, c['tope'] - t))]; v = P._nota(sim.ve(z, p))[0]; b = min(b, (v, p))
            u = b[1][0]
        o = m.step(u); z = sim.avanza(z, u, o)
        if c['meta'](o) <= 0: return True, t + 1
    return False, c['tope']
# semillas 100 en adelante: planifica.py se afino con las 0 a 39
FIN = time.time() + 28                              # ninguna orden pasa del minuto: si no da tiempo, dice cuantos episodios hizo
def tabla(nombre, hace, K, seg, manera, kw={}):
    R = []; O = []; t = P.reloj()
    for k in range(100, 100 + K):
        if time.time() > FIN: break
        c = hace(k); R.append(corre(c, manera, k, seg, **dict(kw))); O.append(c)
    t = (P.reloj() - t) / max(1, len(R)); o = [c['opt']() for c in O if c['opt']]
    print(f"{nombre:18s} {manera + ' ' + ' '.join(f'{a}={b}' for a, b in kw.items()):22s} seg/paso {seg:.2f}  pasos {np.mean([x[1] for x in R]):6.1f}  optimo {np.mean(o) if o else float('nan'):6.1f}  metas {sum(x[0] for x in R)}/{len(R)}  seg/episodio {t:.2f}", flush=True)
# ---------- con la maquina de verdad: PhiCore y dos lenguajes sencillos de esta prueba
class Saltos(Ley):
    "lo visto, casi seguro; lo no visto: 'se queda igual', pero sin fiarse"
    def logp(s, z, u, o): p = .97 if (z, u) in s.c else .3; return math.log(p) if s.predice(z, u) == tuple(o) else math.log((1 - p) / 35)
class Tabla:
    nombre = 'tabla'
    def aplica(s, f): return all(t == 'entero' for t in f['salida'])
    def ajusta(s, H, f, mem, seg):
        c = {}
        for e in H:
            for a, b in zip(e, e[1:]): d = c.setdefault((a[1], b[0]), {}); d[b[1]] = d.get(b[1], 0) + 1
        g = lambda z, u: (lambda q: (q, q))(max(c[(z, u)], key=c[(z, u)].get) if (z, u) in c else z); m = Saltos(g, lambda o: o); m.c = c; m.bits = float(len(c)); return [m]
class Recta:
    nombre = 'recta'
    def aplica(s, f): return all(t == 'real' for t in f['salida'])
    def ajusta(s, H, f, mem, seg):
        X = np.array([a[1] + b[0] + (1.,) for e in H for a, b in zip(e, e[1:])]); Y = np.array([b[1] for e in H for b in e[1:]]); W = np.linalg.solve(X.T @ X + 1e-3 * np.eye(X.shape[1]), X.T @ Y); sd = float((Y - X @ W).std()) + 1e-3; W = W.T.tolist()
        def g(z, u): x = tuple(z) + u + (1.,); q = tuple(sum(a * b for a, b in zip(w, x)) for w in W); return q, q
        m = Ley(g, lambda o: o, sd=sd); m.bits = 30.; return [m]
PIEZAS = {'completa': {}, 'noaprende': dict(aprende=False), 'noduda': dict(duda=False), 'pelado': dict(aprende=False, duda=False, corrige=False)}
def con_maquina(nombre, hace, K, seg, n, manera, vigila=True):
    R = []; fi = 0
    for k in range(100, 100 + K):
        if time.time() > FIN: break
        c = hace(k)
        if manera == 'azar': R.append(corre(c, 'azar', k, seg)); continue
        M = nucleo.PhiCore([Tabla(), Recta()], semilla=k, vigila=vigila, seg=.3); w = c['mundo'](50); M.nuevo(w.forma); M.explora(w, n); fi += M.estado == 'fiable'; R.append(corre(c, 'plan', k, seg, maquina=M, **PIEZAS[manera]))
    print(f"{nombre:18s} {n:4d} observaciones  vigila {int(vigila)}  fiable {fi}/{len(R)}  {manera:10s} pasos {np.mean([x[1] for x in R]):6.1f}  metas {sum(x[0] for x in R)}/{len(R)}", flush=True)
def mantiene(K, sd, empuje, seg, e):
    "quedarse en un punto con ruido. coste = salida^2 (sin gasto de mando). Rival: el regulador lineal optimo (LQR) con la ley de verdad"
    J = []
    for k in range(100, 100 + K):
        if time.time() > FIN: break
        c = carro(0, 0., sd, empuje); m = c['mundo'](k); m.reset(); A, B = np.array([[1, .2], [0, 1]]), np.array([[0.], [.2]]); Q = S = np.eye(2)
        for _ in range(500): G = np.linalg.solve(B.T @ S @ B + 1e-6, B.T @ S @ A); S = Q + A.T @ S @ (A - B @ G)
        meta = lambda o: o[0] ** 2 + o[1] ** 2
        if e.startswith('plan'): d = P.actua(m, c['ley'], meta, 40, seg, mantener=True, corrige='sin' not in e, semilla=k); J.append(np.mean(d['costes'][10:])); continue
        o = (0., 0.); L = []; r = np.random.default_rng(k)
        for t in range(40):
            u = 0. if e == 'nada' else float(-(G @ np.array(o))[0]) if e == 'LQR' else min(np.linspace(-1, 1, 201), key=lambda x: meta(c['ley'].predice(o, (x,)))); o = m.step((max(-1., min(1., float(u))),)); L.append(meta(o))
        J.append(np.mean(L[9:]))
    print(f"mantener ruido {sd} empuje {empuje}  {e:18s} coste medio {np.mean(J):.4f}  episodios {len(J)}", flush=True)
class Indecisa:
    "maquina que dice 'no lo se' con dos leyes: la mas creida es falsa (mandos cambiados o al reves)"
    def __init__(s, c, forma, mala): l = c['ley']; m = Ley(lambda z, u: l.f(z, mala(u)), l.z0, l.ve, l.e, l.sd, l.n); s.forma = forma; s.estado = 'no lo se'; s.C = [(.7, m, 0, 1), (.3, l, 0, 1)]
def duda(nombre, hace, mala, K, seg, manera):
    R = []
    for k in range(100, 100 + K):
        if time.time() > FIN: break
        c = hace(k); R.append(corre(c, 'plan', k, seg, maquina=Indecisa(c, c['mundo'](0).forma, mala), duda=manera == 'duda'))
    print(f"dos leyes, la peor delante: {nombre:12s} {manera:10s} pasos {np.mean([x[1] for x in R]):6.1f}  metas {sum(x[0] for x in R)}/{len(R)}", flush=True)
def raros():
    "modelos incomodos: estado que se modifica por dentro, estado numpy, estado objeto, uno que revienta, meta que da NaN; y el plan de planifica ejecutado a ciegas"
    c = laberinto(100); f = c['ley'].f; ini = c['mundo'](0).reset(); fo = c['mundo'](0).forma
    class Caja:
        def __init__(s, x): s.x = x
    class Muta(Ley):
        def inicia(s, o): return list(o)
        def predice(s, z, u): return f(tuple(z), u)[0]
        def avanza(s, z, u, o): z[:] = o; return z
    class Num(Muta):
        def inicia(s, o): return np.array(o)
        def predice(s, z, u): return f(tuple(map(int, z)), u)[0]
        def avanza(s, z, u, o): return np.array(o)
    class Obj(Muta):
        def inicia(s, o): return Caja(o)
        def predice(s, z, u): return f(z.x, u)[0]
        def avanza(s, z, u, o): return Caja(o)
    class Rompe(Ley):
        def predice(s, z, u): raise ValueError('roto')
    for n, m, meta in (('normal', c['ley'], c['meta']), ('muta', Muta(f, None), c['meta']), ('numpy', Num(f, None), c['meta']), ('objeto', Obj(f, None), c['meta']), ('meta NaN', c['ley'], lambda o: float('nan') if c['meta'](o) else 0), ('revienta', Rompe(f, lambda o: o), c['meta'])):
        z = m.inicia(ini); p = P.planifica(m, z, fo, meta, 40, .3); w = c['mundo'](0); o = w.reset(); [o := w.step(u) for u in p]; a = P.actua(c['mundo'](0), m, meta, 60, .05); print(f"raro {n:9s} plan de {len(p)} pasos (optimo {c['opt']():.0f}), a ciegas llega: {c['meta'](o) == 0}; actua: {a['conseguido']} en {a['pasos']}", flush=True)
MUNDOS = {'laberinto': laberinto, 'resbala15': lambda k: laberinto(k, .15), 'cerradura': cerradura, 'puzle8': ocho, 'registros60': registros, 'carro': carro, 'carro_ruido': lambda k: carro(k, 0., .03), 'mandos': mandos, 'cuesta': cuesta,
          'muros_olvidados': lambda k: laberinto(k, 0., fallos=.3), 'olvida_y_resbala': lambda k: laberinto(k, .15, fallos=.3), 'fuerza_mal40': lambda k: carro(k, .4), 'empuje_oculto': lambda k: carro(k, 0., 0., .4)}
if __name__ == '__main__':
    b, K, e, seg = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]); n = int(sys.argv[5]) if len(sys.argv) > 5 else 0; v = len(sys.argv) < 7
    if b == 'raros': raros()
    elif b == 'dudalab': duda('laberinto', laberinto, lambda u: ((u[0] + 1) % 4,), K, seg, e)
    elif b == 'dudacarro': duda('carro', carro, lambda u: (-u[0],), K, seg, e)
    elif b == 'mantener': mantiene(K, .03, n / 100, seg, e)
    elif b == 'maquina': con_maquina('laberinto 6x6', lambda k: laberinto(k, 0., 6), K, seg, n, e, v)
    elif b == 'maquinareal': con_maquina('carro ruido .03', MUNDOS['carro_ruido'], K, seg, n, e, v)
    else: tabla(b, MUNDOS[b], K, seg, 'plan' if e.startswith('plan') else e, dict(corrige=False) if e == 'plan_sincorregir' else {})
