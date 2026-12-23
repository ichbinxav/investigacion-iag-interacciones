"""uso: 18_experimento.py familia desde hasta [seg]. Mismo pasado al azar de 300 observaciones para todos; decide el nucleo real (PhiCore.piensa)."""
import sys, os, math, time, importlib.util, json
import numpy as np
A = os.path.dirname(os.path.abspath(__file__))
def carga(n, r): s = importlib.util.spec_from_file_location(n, r); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
N = carga('nuc', os.path.join(A, '..', 'nucleo.py')); C = carga('cos18', os.path.join(A, '18_costura.py'))
class Mundo:
    """familias: maquina (elige ecuacion), programa (elige ecuacion), suma (curva + salto de una maquina), tres (programa elige ecuacion y maquina pone salto), ecuacion y azar (controles),
    curvas (maquina que elige entre recta, parabola y seno) y umbral (el signo del mando real elige la ecuacion): estas dos incumplen lo que la costura supone"""
    def __init__(s, fam, sem):
        r = np.random.default_rng([18, sem, len(fam), ord(fam[0])]); s.r = np.random.default_rng([19, sem]); s.fam = fam; s.sd = .05; s.tol = .2; n = 3
        s.forma = dict(entrada=[(0, 2, True), (-2., 2., False)] if fam in ('maquina', 'suma', 'ecuacion', 'azar', 'curvas', 'umbral') else [(0, 7, True), (0, 7, True), (-2., 2., False)], salida=['real'])
        while True:
            s.T = r.integers(0, n, (n, 3)); v = {0}
            for _ in range(4): v |= {int(q) for p in v for q in s.T[p]}
            if len(v) == n and all(len(set(s.T[:, a])) > 1 for a in range(3)): break
        while True:
            s.a = r.uniform(-2, 2, n); s.b = r.uniform(-2, 2, n)
            if min(abs(s.a[i] - s.a[j]) for i in range(n) for j in range(i)) > .5 and min(abs(s.b[i] - s.b[j]) for i in range(n) for j in range(i)) > .6: break
        s.w = r.uniform(1., 2.5); s.p = int(r.integers(4)); s.c = [int(x) for x in r.integers(1, 5, 2)]
    def _g(s, a, b): return [(a + b) % 2, int(a > b), (s.c[0] * a + s.c[1] * b) % 3 % 2, int(a + b > 7)][s.p]
    def reset(s): s.q = 0; return (0.,)
    def limpio(s, u):
        x = u[-1]
        if s.fam == 'maquina': return (s.a[s.q] * x + s.b[s.q],)
        if s.fam == 'suma': return (math.sin(s.w * x) + s.b[s.q],)
        if s.fam == 'programa': i = s._g(u[0], u[1]); return (s.a[i] * x + s.b[i],)
        if s.fam == 'tres': return (s.a[s._g(u[0], u[1])] * x + s.b[s.q],)
        if s.fam == 'ecuacion': return (s.a[0] * x + .5 * s.b[1] * u[0] + math.sin(s.w * x),)
        if s.fam == 'curvas': return ((s.a[0] * x, s.a[1] * (x * x - 1.5), 1.5 * math.sin(2 * x + s.w))[s.q] + s.b[s.q],)
        if s.fam == 'umbral': i = (s.q + int(x > 0)) % 3; return (s.a[i] * x + s.b[i],)
        return (0.,)
    def step(s, u):
        y = s.limpio(u)[0] + (s.r.normal() * (1. if s.fam == 'azar' else s.sd)); s.q = int(s.T[s.q, u[0] % 3]); return (y,)
def alea(f, r): return tuple(int(r.integers(a, b + 1)) if e else float(r.uniform(a, b)) for a, b, e in f['entrada'])
class Casillas:
    "rival sencillo y fuerte: una recta por cada casilla; la casilla son los mandos enteros de los ultimos k pasos (o su suma, mayor-que, resto). Se queda la mejor en 1/3 aparte y reajusta"
    def __init__(s, E, forma):
        s.k = len(forma['entrada']) - 1; K = [lambda h: ()] + [lambda h, d=d: tuple(h[-d:]) for d in (1, 2, 3)] + [lambda h, d=d: tuple(h[-1 - d:-1]) for d in (1, 2, 3)] + [lambda h, m=m: sum(h[-1]) % m for m in (2, 3)] + [lambda h: h[-1][0] > h[-1][-1]]
        D = []
        for i, e in enumerate(E):
            h = [()]
            for u, o in e[1:]: h.append(tuple(u[:s.k])); D.append((i % 3 == 2, list(h), u[-1], o[0]))
        q = []
        for f in K:
            for g in (1, 5): s.f, s.g = f, g; s._aj([d for d in D if not d[0]]); q.append((np.mean([min(1., abs(s._p(h, x) - y)) for v, h, x, y in D if v]), g, len(q), f))
        _, s.g, _, s.f = min(q); s._aj(D)
    def _aj(s, D):
        G = {}
        for _, h, x, y in D: G.setdefault(s.f(h), []).append((x, y))
        fit = lambda L: np.linalg.lstsq(np.vander([a for a, _ in L], s.g + 1), [b for _, b in L], rcond=None)[0]
        s.t = {c: fit(L) for c, L in G.items() if len(L) >= s.g + 3}; s.r = fit([p for L in G.values() for p in L])
    def _p(s, h, x): return float(np.polyval(s.t.get(s.f(h), s.r), x))
    def inicia(s, o): return [()]
    def predice(s, z, u): return (s._p(z + [tuple(u[:s.k])], u[-1]),)
    def avanza(s, z, u, o): return z + [tuple(u[:s.k])]
def nota(m, w):
    r = np.random.default_rng(5); ok = n = 0
    for _ in range(20):
        z = m.inicia(w.reset())
        for _ in range(15): u = alea(w.forma, r); v = w.limpio(u); p = m.predice(z, u); o = w.step(u); z = m.avanza(z, u, o); ok += abs(p[0] - v[0]) <= w.tol; n += 1
    return round(ok / n, 3)
if __name__ == '__main__':
    fam, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); seg = float(sys.argv[4]) if len(sys.argv) > 4 else 1.; L = [l for x in N.carga('lenguajes', 'LENGUAJES') for l in x]; en = [l for l in L if l.nombre in ('automatas', 'programas')]
    for sem in range(a, b):
        w = Mundo(fam, sem); r = np.random.default_rng([3, sem]); E = []; n = 0
        while n < 300:
            e = [(None, w.reset())]
            for _ in range(12): u = alea(w.forma, r); e.append((u, w.step(u)))
            E.append(e); n += 13
        d = dict(fam=fam, sem=sem)
        for nom, le in (('nucleo', L), ('costura', L + [C.Costura(en)])):
            t = time.process_time(); p = N.PhiCore(lenguajes=le, seg=seg); p.nuevo(w.forma); p.E = E; p.n = n; p.piensa(); d[nom] = nota(p.predictor(), w); d['s_' + nom] = round(time.process_time() - t, 1); d['e_' + nom] = p.estado; d['l_' + nom] = p.predictor().texto()[:110]
            if nom == 'costura':
                R = [(c[1], c[3]) for c in p.C if c[3] is not None]; d['cand'] = [(l.nombre, round(m.bits), nota(m, w)) for m, l in R][:5]; d['err'] = p.registro
        d['casillas'] = nota(Casillas(E, w.forma), w); print(json.dumps(d, ensure_ascii=False), flush=True)
