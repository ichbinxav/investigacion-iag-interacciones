"""Primera prueba de los lenguajes JUNTOS, en mundos de practica mios (no el examen). Uso: junta_prueba.py tipo semilla"""
import sys, os, math, time, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, nucleo
if os.environ.get('ARREGLO'):   # arreglos del revisor, en memoria, para medirlos con los lenguajes de verdad
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'revision_nucleo.py')).read(); ns = {}; exec(src[src.index('CAMBIOS = dict('):src.index("if os.environ.get('ARREGLO')")], ns)
    T = open(nucleo.__file__).read()
    for k in os.environ['ARREGLO'].split(','):
        for a, b in ns['CAMBIOS'][k]: assert T.count(a) == 1, (k, a); T = T.replace(a, b)
    exec(compile(T, nucleo.__file__, 'exec'), nucleo.__dict__)
class U:
    def __init__(s, tipo, k):
        s.t, s.r, s.n = tipo, np.random.default_rng([k, 31]), 0; r = s.r; s.tol = 0
        if tipo in ('lineal', 'cambia', 'azar', 'pequeno', 'episodio'): s.forma = dict(entrada=[(0, 4, True)], salida=['entero']); s.a, s.c = map(int, r.integers(1, 5, 2))
        if tipo == 'mixta': s.forma = dict(entrada=[(0, 4, True)], salida=['entero', 'real']); s.a, s.c = map(int, r.integers(1, 5, 2)); s.tol = .01
        if tipo == 'tabla': s.forma = dict(entrada=[(0, 2, True)], salida=['entero'] * 3); s.T = r.integers(0, 4, (4, 4, 3))
        if tipo == 'oculto': s.forma = dict(entrada=[(0, 1, True)], salida=['entero']); s.d = r.integers(0, 4, (4, 2)); s.o = np.array([0, 1, 0, 2])
        if tipo == 'fisica': s.forma = dict(entrada=[(-1., 1., False)], salida=['real']); s.w = r.uniform(.2, .6), r.uniform(.2, .5); s.tol = .02
        if tipo == 'funcion': s.forma = dict(entrada=[(0, 1, True)] * 5, salida=['entero']); s.i = r.choice(5, 3, replace=False)
    def _x0(s):
        r = s.r
        return dict(lineal=lambda: int(r.integers(5)), pequeno=lambda: int(r.integers(5)), episodio=lambda: int(r.integers(5)), mixta=lambda: int(r.integers(5)), cambia=lambda: int(r.integers(5)), azar=lambda: int(r.integers(5)), tabla=lambda: tuple(map(int, r.integers(0, 4, 3))), oculto=lambda: int(r.integers(4)), fisica=lambda: float(r.uniform(-1, 1)), funcion=lambda: 0)[s.t]()
    def _sal(s, x): return (x, 7.) if s.t == 'mixta' else tuple(x) if s.t == 'tabla' else (int(s.o[x]),) if s.t == 'oculto' else (x,)
    def _sig(s, u):
        x = s.x
        if s.t == 'pequeno': return (s.a * x + (s.c % 4 + 1 if s.n > 170 and u[0] == 0 else s.c) * (u[0] + 1)) % 5
        if s.t == 'episodio': return (x + u[0] + s.k) % 5
        if s.t in ('lineal', 'azar', 'mixta'): return (s.a * x + s.c * u[0]) % 5
        if s.t == 'cambia': a = s.a % 4 + 1 if s.n > 170 else s.a; return (a * x + s.c * u[0]) % 5
        if s.t == 'tabla': return (int(s.T[x[0], x[1], u[0]]), (x[1] + x[2] + u[0]) % 4, x[0])
        if s.t == 'oculto': return int(s.d[x, u[0]])
        if s.t == 'fisica': return s.w[0] * x + s.w[1] * math.sin(3 * x) + u[0] * .5
        if s.t == 'funcion': b = [u[i] for i in s.i]; return (b[0] & b[1]) ^ b[2]
    def limpio(s, u): return s._sal(s._sig(u))
    def reset(s): s.n += 1; s.k = int(s.r.integers(5)); s.x = s._x0(); return s._sal(s.x)
    def step(s, u):
        v = s._sig(u); s.n += 1; r = s.r
        if s.t == 'azar': v = int(r.integers(5))
        elif s.t == 'fisica': v += .005 * r.normal()
        elif s.t in ('lineal', 'cambia', 'pequeno', 'mixta') and r.random() < .05: v = int(r.integers(5))
        s.x = v; return s._sal(v)
t, k = sys.argv[1], int(sys.argv[2]); q = time.time(); L = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x]
if os.environ.get('EXTRA'):   # lenguajes candidatos de phi_core/candidatos, por nombre de archivo sin .py, separados por comas
    import importlib.util
    for f in os.environ['EXTRA'].split(','):
        sp = importlib.util.spec_from_file_location('cand_' + f, os.path.join(nucleo.AQUI, 'candidatos', f + '.py')); m = importlib.util.module_from_spec(sp); sys.modules[sp.name] = m; sp.loader.exec_module(m); L += m.LENGUAJES
r = nucleo.examina(U(t, k), nucleo.PhiCore(L, semilla=k), n=int(os.environ.get('N', 300))); r.update(tipo=t, k=k, arreglo=os.environ.get('ARREGLO', ''), extra=os.environ.get('EXTRA', ''), n=int(os.environ.get('N', 300)), reloj=round(time.time() - q, 1)); print(json.dumps(r, default=str))
