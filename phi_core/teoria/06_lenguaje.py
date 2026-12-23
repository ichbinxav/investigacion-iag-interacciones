"""Enchufe: lenguaje 'disfraz' para el nucleo y prueba con mundos propios (no son los del examen). uso: 06_lenguaje.py mundo observaciones"""
import importlib.util, os, sys, math, time
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__))
def trae(n, p): sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
d = trae('d6', os.path.join(AQ, '06_disfraz.py'))
class Tabla:
    def __init__(s, T, e): s.T, s.e, s.n = T, e, len(T); s.bits = 3 * math.lgamma(s.n + 1) / math.log(2)
    def inicia(s, o): return None
    def avanza(s, z, u, o): return None
    def predice(s, z, u): return (int(s.T[u[0], u[1]]),)
    def logp(s, z, u, o): return math.log(1 - s.e if o[0] == s.T[u[0], u[1]] else s.e / (s.n - 1)) if 0 <= o[0] < s.n else -30.
    def texto(s): return f'suma mod {s.n} con otras etiquetas [falla {s.e:.0%}]'
class Disfraz:
    nombre = 'disfraz'
    def aplica(s, f): E = f['entrada']; return len(E) == 2 and all(e and a == 0 and b == E[0][1] for a, b, e in E) and E[0][1] >= 3 and list(f['salida']) == ['entero']
    def ajusta(s, H, f, mem, seg):
        n = f['entrada'][0][1] + 1; D = np.array([(*u, o[0]) for e in H for u, o in e[1:]]); D = D[(D[:, 2] >= 0) & (D[:, 2] < n)] if len(D) else D
        if len(D) < 2.5 * n: return []            # por debajo del umbral no hay nada que deducir: ni lo intenta
        a, T = d.disfraz(D, n, min(.5, seg)); return [Tabla(T, (len(D) - a + .5) / (len(D) + 1))] if a > .6 * len(D) else []
class Mundo:
    tol = 0
    def __init__(s, F, e, sem): s.F, s.e, s.r = F, e, np.random.default_rng([9, sem]); s.forma = dict(entrada=[(0, len(F) - 1, True)] * 2, salida=['entero'])
    def reset(s): return (0,)
    def limpio(s, u): return (int(s.F[u[0], u[1]]),)
    def step(s, u): return s.limpio(u) if s.r.random() >= s.e else (int(s.r.integers(len(s.F))),)
def mundo(q, k):
    r = np.random.default_rng([4, k])
    if q[0] == 'Z': return Mundo(d.disfraza(d.grupo(q), r), .1, k)
    i, j = np.indices((16, 16)); return Mundo({'max': np.maximum(i, j), 'resta': (i - j) % 16, 'azar': r.integers(16, size=(16, 16)), 'D16': d.disfraza(d.grupo('D16'), r)}[q], .1, k)
if __name__ == '__main__':
    # solo con el lenguaje 'programas' (el que trata funciones enteras): cargar todos no cabe en 60 segundos con el portatil ocupado
    N = trae('nuc', os.path.join(AQ, '..', 'nucleo.py')); pr = trae('pr', os.path.join(AQ, '..', 'lenguajes', 'programas.py')); q, n, k = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for con in (0, 1):
        x = N.examina(mundo(q, k), N.PhiCore(list(pr.LENGUAJES) + [Disfraz()] * con, k), n); print(q, n, k, 'con' if con else 'sin', round(x['acierto'], 3), x['estado'], x['lenguaje'], x['seg'], x['errores'], flush=True)
