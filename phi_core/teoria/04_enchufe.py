"""Lenguaje para el nucleo (clase Forma: 20 lineas) y prueba dentro de PhiCore con mundos propios, frente al mismo lenguaje sin la forma."""
import os, sys, math, itertools, time, importlib.util
from types import SimpleNamespace as NS
import numpy as np
d = os.path.dirname(os.path.abspath(__file__))
def trae(n, f): s = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
F = trae('f04', d + '/04_forma.py')
class Forma:
    nombre = 'forma del error'
    def __init__(s, con=True): s.con = con
    def _U(s, f): return list(itertools.product(*[range(a, b + 1) for a, b, _ in f['entrada']]))
    def aplica(s, f): return all(e for *_, e in f['entrada']) and math.prod(b - a + 1 for a, b, _ in f['entrada']) <= 5 and all(t == 'entero' for t in f['salida'])
    def ajusta(s, H, f, mem, seg):
        L = {u: chr(97 + i) for i, u in enumerate(s._U(f))}; A = sorted(L.values()); E = [[(L[tuple(u)], o) for u, o in e[1:]] for e in H]; K = len({o for e in E for _, o in e}) + 1
        P = [F.menu(E, A, K), F.fusion(E, A, K)]
        if s.con: S, t, sc = F.forma(E, A, K, seg=seg / 2); P += [(sorted(S), t, sc), F.remata(E, A, K, t)]
        return [s._modelo(n, t, L, K) for n, t, _ in sorted(P, key=lambda x: -x[2])]
    def _modelo(s, n, t, L, K):
        def logp(z, u, o):
            c = t.t.get((z, L[tuple(u)])) or t.b.get(L[tuple(u)]) or {}; return math.log((c.get(o, 0) + F.AL) / (sum(c.values()) + F.AL * K))
        return NS(bits=20., inicia=lambda o: t.z0, predice=lambda z, u: t.pred(z, L[tuple(u)]), logp=logp, avanza=lambda z, u, o: t.av(z, L[tuple(u)]), texto=lambda: 'pieza: ' + str(n))
if __name__ == '__main__':
    N = trae('nuc', d + '/../nucleo.py'); X = trae('x04', d + '/04_experimento.py'); fam = sys.argv[1]; R = []; t0 = time.time()
    class Mundo:
        forma = dict(entrada=[(0, 2, True)], salida=['entero']); tol = 0
        def __init__(s, T, S, k): s.T, s.S, s.r = T, S, np.random.default_rng([9, k])
        def reset(s): s.z = 0; return (0,)
        def limpio(s, u): return (int(s.S[s.z, u[0]]),)
        def step(s, u): o = s.limpio(u)[0]; s.z = s.T[s.z, u[0]]; return (int(s.r.integers(3)) if s.r.random() < .05 else o,)
    for k in range(int(sys.argv[2]), int(sys.argv[2]) + 60):
        if time.time() - t0 > 46: break
        r = np.random.default_rng([4, k]); T, S = X.mundo(fam, r)
        while not X.interesa(T, S): T, S = X.mundo(fam, r)
        q = [N.examina(Mundo(T, S, k), N.PhiCore([Forma(c)], semilla=k), n=300) for c in (True, False)]; R.append([x['acierto'] for x in q] + [x['estado'] == 'fiable' for x in q] + [x['seg'] for x in q])
        for x in q:
            if x['errores']: print(x['errores'])
    R = np.array(R, float); D = R[:, 0] - R[:, 1]; print(fam, 'n', len(R), 'acierto con/sin, fiable con/sin, seg con/sin', R.mean(0).round(3).tolist(), 'dif %.3f+-%.3f' % (D.mean(), 2 * D.std() / len(D) ** .5), flush=True)
