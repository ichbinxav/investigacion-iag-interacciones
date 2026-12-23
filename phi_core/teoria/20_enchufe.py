"""Enchufe al nucleo (sin tocarlo) y prueba del contrafactual: ¿simular la base sobre la ley hallada da el coste que la base tendria de verdad?
Universos de juguete propios: y=(a*x+c) mod 7 con ruido. Lenguaje de juguete propio (49 leyes)."""
import importlib.util, math, os, sys
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location('nucleo', os.path.join(AQ, '..', 'nucleo.py')); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
# ==== ENCHUFE
class Suena:
    "la ley hallada, usada como universo: no gasta observaciones"
    def __init__(s, ley, E, r): s.m, s.r, s.O = ley, r, sorted({o for e in E for _, o in e}); s.i = [e[0][1] for e in E]
    def reset(s): o = s.i[s.r.integers(len(s.i))]; s.z = s.m.inicia(o); return o
    def step(s, u):
        O = sorted({*s.O, s.m.predice(s.z, u)}); p = np.exp([s.m.logp(s.z, u, o) for o in O]); o = O[s.r.choice(len(p), p=p / p.sum())]; s.z = s.m.avanza(s.z, u, o); return o
def coste_base(nueva, mundo, forma, tope):
    "observaciones hasta 'fiable' de una maquina sin curiosidad"
    q = nueva(); q.nuevo(forma)
    while q.n < tope and q.estado != 'fiable': q.explora(mundo, min(12, tope - q.n))
    return q.n
class Libro:
    def __init__(s, eps=.1, F0=24.): s.eps, s.F = eps, F0
    def puede(s, gastado, c=1): return gastado + c <= s.F
    def cierra(s, coste, base): s.F += (1 + s.eps) * base - coste      # base: medida si se llego a correr; si no, coste_base(nueva, Suena(...))
# ==== juguete
class Ley:
    bits = 5.6
    def __init__(s, a, c, e): s.a, s.c, s.e = a, c, e
    def inicia(s, o): return 0
    def avanza(s, z, u, o): return 0
    def predice(s, z, u): return ((s.a * u[0] + s.c) % 7,)
    def logp(s, z, u, o): return math.log(1 - s.e if o == s.predice(z, u) else s.e / 6)
    def texto(s): return f'({s.a}x+{s.c})%7 ruido {s.e:.2f}'
class Leng:
    nombre = 'afin7'
    def aplica(s, f): return True
    def ajusta(s, E, f, mem, seg):
        D = [(u[0], o[0]) for e in E for u, o in e[1:]]; R = sorted((sum((a * x + c) % 7 != y for x, y in D), a, c) for a in range(7) for c in range(7))[:4]
        return [Ley(a, c, min(.8, (k + .5) / (len(D) + 1))) for k, a, c in R]
class Mundo:
    def __init__(s, r, ruido): s.r, s.e, s.a, s.c = r, ruido, int(r.integers(1, 7)), int(r.integers(7))
    def reset(s): return (0,)
    def step(s, u): return ((s.a * u[0] + s.c) % 7,) if s.r.random() > s.e else (int(s.r.choice([y for y in range(7) if y != (s.a * u[0] + s.c) % 7])),)
if __name__ == '__main__':
    F = dict(entrada=[(0, 48, True)], salida=['entero']); n = 40; top = 400
    for ruido in map(float, sys.argv[1:] or (0, .2, .4)):
        V, S, bien = [], [], 0
        for i in range(n):
            r = np.random.default_rng([200, i]); w = Mundo(r, ruido); nueva = lambda j=[0]: (j.__setitem__(0, j[0] + 1), K.PhiCore([Leng()], semilla=1000 * i + j[0]))[1]
            V.append(np.mean([coste_base(nueva, w, F, top) for _ in range(3)])); q = nueva(); q.nuevo(F)
            while q.n < top and q.estado != 'fiable': q.explora(w, 12)
            m = q.predictor(); bien += getattr(m, 'a', None) == w.a and getattr(m, 'c', None) == w.c
            S.append(np.mean([coste_base(nueva, Suena(m, q.E, r), F, top) for _ in range(3)]))
        V, S = np.array(V), np.array(S); d = S - V; print(f'ruido {ruido}: base real {V.mean():.1f}, base sonada {S.mean():.1f}, diferencia {d.mean():+.1f} +- {d.std()/n**.5:.1f} (tope alcanzado: real {np.mean(V>=top):.0%}, sonada {np.mean(S>=top):.0%}); ley correcta {bien}/{n}', flush=True)
