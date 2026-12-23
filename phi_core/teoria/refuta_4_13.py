"""Refutador 4, resultado 13. a: cotas en familias al azar por programacion dinamica propia. b: contraejemplo al punto 4 tal como esta resumido (kappa = M/media).
c N obs tipos: rival que faltaba DENTRO del nucleo: 'cobertura' (caso mas lejano a lo visto) hasta que alguna sospecha pasa de 0,25, y luego la misma regla que SONDA."""
import sys, os, itertools as it, math, importlib.util
from fractions import Fraction as Q
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); modo = sys.argv[1]
def optimo(X, H, p):
    "menor media de T: orden fijo de casos (antes de tocar no se aprende nada mas que 'no'), por DP sobre conjuntos preguntados"
    V = {(1 << X) - 1: 0.}
    for S in range((1 << X) - 2, -1, -1): V[S] = sum(q for h, q in zip(H, p) if not h & S) + min(V[S | 1 << x] for x in range(X) if not S >> x & 1)
    return V[0]
if modo == 'a':
    r = np.random.default_rng(41); mal = mal2 = malc = 0; peor = 9
    for _ in range(4000):
        X = int(r.integers(2, 8)); H = sorted({int(x) for x in r.integers(1, 1 << X, int(r.integers(1, 12)))}); p = r.dirichlet(np.full(len(H), r.choice([.2, 1, 5]))); c = np.array([sum(q for h, q in zip(H, p) if h >> x & 1) for x in range(X)]); C = np.r_[0, np.cumsum(np.sort(c)[::-1])]; o = optimo(X, H, p)
        cota = np.maximum(0, 1 - C).sum(); M = c.max(); mal += cota > o + 1e-9; mal2 += (1 / M + 1) / 2 > cota + 1e-9; peor = min(peor, o / cota)
        g = r.integers(0, 3, len(H)); cap = 0
        for j in range(3):
            cj = np.array([sum(q for h, q, k in zip(H, p, g) if k == j and h >> x & 1) for x in range(X)]); cap += np.maximum(0, p[g == j].sum() - np.r_[0, np.cumsum(np.sort(cj)[::-1])]).sum()
        malc += cap > o + 1e-9
        d = {bin(h).count('1') for h in H}
        if len(d) == 1: k = M / c.mean(); assert X / d.copy().pop() / o < 2 * k + 1e-9
    print('4000 familias: cota de cargas violada', mal, '| cota 1/M', mal2, '| capas', malc, '| optimo/cota minimo', peor)
if modo == 'b':
    # X=N casos. A = N/2 casos; A+x; {z}. pesos casi todo en las dos primeras. dos candidatos difieren en >= 1/N = p, luego beta=1
    for N in (100, 1000, 10000):
        e = 1e-3 / N; medias = (1 - e) / 2 * (.5 + .5 + 1 / N) + e / N; M = 1 - e; k = M / medias; techo = 2 * k * (math.log(3) + 1 + 2 / N)
        azar = N * 1.0        # para decidir entre A y A+x hay que preguntar x: media N con repeticion (sin repeticion, (N+1)/2)
        bueno = 3.           # preguntar x, un caso de A y z: identifica siempre
        print(f'N={N} kappa=M/media={k:.2f} techo resumido={techo:.1f} ganancia real: con repeticion {azar / bueno:.0f}, azar sin repetir {(N + 1) / 2 / bueno:.0f}; con kappa=M/p el techo es {2 * M * N * (math.log(3) + 1 + 2 / N):.0f}')
if modo == 'c':
    s = importlib.util.spec_from_file_location('e13', os.path.join(AQ, '13_enchufe.py')); e = importlib.util.module_from_spec(s); s.loader.exec_module(e); nuc = e.nucleo
    class Cob(e.Sonda):
        def _prueba(s):
            if s.ley is None or s.post is None or s.fr > .25 or s.r.random() < .25: return super()._prueba()
            U = [s._u() for _ in range(150)]; Z = np.array([s.E[-1][-1][1] + u for u in U]); q = s.post @ s._lits(Z)[0]
            if q.max() > .25: return U[int(np.argmin(abs(q - .5)))]
            V = np.array([a[1] + b[0] for g in s.E for a, b in zip(g, g[1:])]); return U[int((Z[:, None] != V[None]).sum(2).min(1).argmax())]
    class Extremos(Cob):
        "rival sin probabilidades: preguntas al azar hechas de valores tipicos (0, maximo, o igual a otro), y luego la misma regla"
        def _prueba(s):
            if s.ley is None or s.post is None or s.fr > .25 or s.r.random() < .25: return e.Sonda._prueba(s)
            U = [s._u() for _ in range(150)]; Z = np.array([s.E[-1][-1][1] + u for u in U]); q = s.post @ s._lits(Z)[0]
            if q.max() > .25: return U[int(np.argmin(abs(q - .5)))]
            u = list(s._u()); x = s.E[-1][-1][1][0]
            for i in range(len(u)):
                t = s.r.random()
                if t < .3: u[i] = 0
                elif t < .6: u[i] = s.K - 1
                elif t < .8: u[i] = x
            return tuple(u)
    N, n = int(sys.argv[2]), int(sys.argv[3])
    for tipo in sys.argv[4].split(','):
        T = {}
        for nom, cl in (('azar+parche', e.Sonda), ('cobertura', Cob), ('extremos', Extremos), ('sonda', e.Sonda)):
            R = []
            for k in range(N):
                m = cl([e.Lineal()], semilla=k, elige=nom != 'azar+parche'); m.pregunta = nom != 'azar+parche'; w = e.U7(k, tipo); f = nuc.Fachada(); f.reset, f.step = w.reset, w.step; m.nuevo(w.forma); m.explora(f, n); R.append(e.mide(w, m, 150))
            T[nom] = np.array(R); print(f'{tipo} obs {n} {nom:12s} normal {T[nom][:, 0].mean():.3f} excepcion {T[nom][:, 1].mean():.3f}', flush=True)
        for v in ('cobertura', 'extremos'): d = T['sonda'][:, 1] - T[v][:, 1]; print(f'   sonda - {v}: {d.mean():+.3f} +- {1.96 * d.std() / N ** .5:.3f}', flush=True)
