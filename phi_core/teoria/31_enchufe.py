"""31, enchufe: PhiCore de verdad, solo con su lenguaje de automatas, en automatas propios de este archivo (no los de universos/).
uso: 31_enchufe.py estados semilla_desde semilla_hasta obs [cerradura]"""
import sys, os, random, importlib.util
from collections import deque
sys.dont_write_bytecode = True
d = os.path.dirname(os.path.abspath(__file__))
def carga(n, f): e = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(e); sys.modules[n] = m; e.loader.exec_module(m); return m
import numba; _nj = numba.njit; numba.njit = lambda *a, **k: _nj(*a, **k) if a else _nj(**{**k, 'cache': True})  # solo para no recompilar; usar con NUMBA_CACHE_DIR en temporales
N = carga('nuc', d + '/../nucleo.py')
class Abre(N.PhiCore):
    "la pregunta que abre: el primer paso del camino mas corto hacia una discordia entre dos leyes vivas"
    planes = abiertas = 0; tope = 40
    def _prueba(s):
        if not s.op['elige'] or s.r.random() < .25: return s._u()
        k = [i for i, c in enumerate(s.C[:5]) if c[3] is not None and i < len(s.zs)]
        if len(k) < 2: return super()._prueba()
        M = [s.C[i][1] for i in k]; Q = deque([([s.zs[i] for i in k], None, 0)]); V = set(); s.planes += 1
        for _ in range(s.tope):
            if not Q: break
            Z, u0, g = Q.popleft()
            for u in {s._u() for _ in range(8)}:
                O = [m.predice(z, u) for m, z in zip(M, Z)]
                if any(o != O[0] for o in O): s.abiertas += g > 0; return u0 or u
                Y = [m.avanza(z, u, O[0]) for m, z in zip(M, Z)]; h = repr(Y)
                if h not in V: V.add(h); Q.append((Y, u0 or u, g + 1))
        return super()._prueba()
class Mundo:
    forma = dict(entrada=[(0, 2, True)], salida=['entero']); tol = 0
    def __init__(s, M, ruido, r): s.M, s.q, s.r = M, ruido, r
    def reset(s): s.z = 0; return (0,)
    def limpio(s, u): return (s.M[1][s.z][u[0]],)
    def step(s, u): o = s.limpio(u)[0]; s.z = s.M[0][s.z][u[0]]; return (1 - o if s.r.random() < s.q else o,)
def mundo(r, n, cerr):
    if cerr: c = [r.randrange(3) for _ in range(n)]; return [[(i + 1) % n if u == c[i] else 0 for u in range(3)] for i in range(n)], [[int(i == n - 1 and u == c[i]) for u in range(3)] for i in range(n)]
    return [[r.randrange(n) for _ in range(3)] for _ in range(n)], [[r.randrange(2) for _ in range(3)] for _ in range(n)]
if __name__ == '__main__':
    n, a, b, obs = map(int, sys.argv[1:5]); L = carga('autom', d + '/../lenguajes/automatas.py').LENGUAJES
    print([l.nombre for l in L]); G = []
    for s in range(a, b):
        f = []; tt = []
        for C in (N.PhiCore, Abre):
            M = mundo(random.Random(s), n, len(sys.argv) > 5); p = C(lenguajes=L, semilla=s, seg=.15); e = N.examina(Mundo(M, .02, random.Random(s + 99)), p, n=obs); f.append(e["acierto"]); tt.append(e["seg"])
        G.append(f); print(s, [round(x, 3) for x in f], "seg", tt, "planes", p.planes, 'con apertura', p.abiertas, e['estado'], e['lenguaje'], e['errores'][:1], flush=True)
    print('media', [round(sum(x[i] for x in G) / len(G), 3) for i in (0, 1)], 'gana/empata/pierde', sum(x[1] > x[0] for x in G), sum(x[1] == x[0] for x in G), sum(x[1] < x[0] for x in G))
