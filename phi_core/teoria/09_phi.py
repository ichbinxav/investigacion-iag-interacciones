"""La medida aplicada a PHI CORE de verdad. Una vida = 2 piezas x 2 leyes de una familia. Luego los mismos examenes con distintas vidas en la cabeza.
Uso: 09_phi.py carpeta segundos   (se corta y sigue: cada mundo vivido se guarda). Una linea por familia en carpeta/phi.jsonl
Los relojes de los lenguajes cuentan CPU, no reloj de pared, para que la carga del portatil no los deje sin tiempo."""
import sys, os, json, time, copy, pickle, types, itertools as it, numpy as np, importlib.util
import numba; _nj = numba.njit; numba.njit = lambda *a, **k: _nj(*a, **{**k, 'cache': True})      # lo compilado se guarda en NUMBA_CACHE_DIR
PARED = time.time; time.perf_counter = time.process_time; time.time = time.process_time; time.monotonic = time.process_time
A = os.path.dirname(os.path.abspath(__file__)); T0 = PARED(); DIRT, SEG = sys.argv[1], float(sys.argv[2])
def mod(n, r): s = importlib.util.spec_from_file_location(n, r); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
N = mod('nucleo', os.path.join(A, '..', 'nucleo.py')); p = 7; X = list(it.product(range(p), repeat=2))
L = [l for x in ('enteros', 'programas') for l in mod('lenguajes_' + x, os.path.join(A, '..', 'lenguajes', x + '.py')).LENGUAJES]      # los dos que hablan de funciones enteras sin estado
DIR = [(1, k) for k in range(p)] + [(0, 1)]
class Mundo:
    forma = dict(entrada=[(0, p - 1, True)] * 2, salida=['entero'])
    def __init__(s, pi, a, b): s.d = pi, a, b
    def f(s, u): pi, a, b = s.d; return (int(pi[(a * u[0] + b * u[1]) % p]),)
    def reset(s): return s.f((0, 0))
    def step(s, u): return s.f(u)
def mundo(rho, mult, dirs, r, pz=None):
    "pi = izq . rho . der ; pz fija la parte izquierda (la pieza)"
    m, c = pz or (int(r.choice(mult)), int(r.integers(p))); k, d = int(r.integers(1, p)), int(r.integers(p)); a, b = DIR[int(r.choice(dirs))]
    return Mundo([(m * int(rho[(k * t + d) % p]) + c) % p for t in range(p)], a, b), (m, c)
def corre(w, mem, n, sem, vive):
    q = N.PhiCore(L, semilla=sem, elige=False, largo=10 if vive else n + 1, seg=.35)
    if mem: q.mem, q.exito = copy.deepcopy(mem)
    q.nuevo(w.forma); q.prox = 10 ** 9; f = N.Fachada(); f.reset, f.step = w.reset, w.step; q.explora(f, n); m = q.predictor()
    if vive: q.acaba()
    return float(np.mean([m.predice(m.inicia(w.reset()), u) == w.f(u) for u in X])), (q.mem, q.exito)
def planes(i):
    r = np.random.default_rng([909, i]); R = [r.permutation(p), r.permutation(p)]; V = []
    for rho in R:
        W = []
        for _ in range(2):
            pz = None
            for _ in range(2): w, pz = mundo(rho, [1, 2, 4], range(4), r, pz); W.append(w)
        V.append((W, pz))
    B = range(4, 8); return V, dict(misma=V[0][0][3], pieza=mundo(R[0], None, B, r, V[0][1])[0], familia=mundo(R[0], [3, 5, 6], B, r)[0])
sal, cp = os.path.join(DIRT, 'phi.jsonl'), os.path.join(DIRT, 'phi.pkl'); i = sum(1 for _ in open(sal)) if os.path.exists(sal) else 0
while True:
    V, ex = planes(i); C = pickle.load(open(cp, 'rb')) if os.path.exists(cp) else {}; C = C if C.get('i') == i else dict(i=i, mem=[None, None, None], ac=[], ex={})
    tareas = [('v', a, b) for a in (0, 1) for b in range(4)] + [('e', k, j, n) for n in (12, 24) for k in ex for j in range(3)]
    for t in tareas:
        if t in C: continue
        if PARED() - T0 > SEG: print('hecho hasta', i, t); sys.exit()
        if t[0] == 'v': a, C['mem'][t[1]] = corre(V[t[1]][0][t[2]], C['mem'][t[1]], 150, i, True); C['ac'].append(a)
        else: C['ex'].setdefault(f'{t[1]}{t[3]}', []).append(corre(ex[t[1]], C['mem'][t[2]], t[3], 1000 + i, False)[0])      # vida propia, ajena, ninguna
        C[t] = 1; pickle.dump(C, open(cp + '.t', 'wb')); os.replace(cp + '.t', cp)
    open(sal, 'a').write(json.dumps(dict(vida=C['ac'], **C['ex'])) + '\n'); i += 1
