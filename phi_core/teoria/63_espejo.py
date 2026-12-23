"""El sello del sueno en PHI CORE. Uso: 63_espejo.py mundo semilla [n] [suenos]. Mundos propios, sin ruido, no son los de phi_core/universos.
Vive el mundo, dice una ley h; luego la misma maquina (vacia, otro dado) vive DENTRO de h y se mira si vuelve a decir h."""
import sys, os, random, copy, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import nucleo
SEG = .15  # segundos de proceso por lenguaje y pensada
class Mundo:
    tol = .05
    def __init__(s, ent, f, z0): s.forma = dict(entrada=ent, salida=['entero']); s.f, s.z0 = f, z0; s.z = z0
    def reset(s): s.z = s.z0; return (0,)
    def limpio(s, u): return (int(s.f(s.z, u)[1]),)
    def step(s, u): s.z, o = s.f(s.z, u); return (int(o),)
def tabla(k, q, sem): r = random.Random(sem); T = [r.randrange(q) for _ in range(k)]; return Mundo([(0, k - 1, True)], lambda z, u: (z, T[u[0]]), 0)
def automata(k, a, q, sem):
    r = random.Random(sem); D = [[r.randrange(k) for _ in range(a)] for _ in range(k)]; S = [r.randrange(q) for _ in range(k)]
    return Mundo([(0, a - 1, True)], lambda z, u: (D[z][u[0]], S[D[z][u[0]]]), 0)
M = {'lineal': lambda s: Mundo([(0, 20, True)], lambda z, u: (z, 3 * u[0] + 2), 0), 'cuenta5': lambda s: Mundo([(0, 3, True)], lambda z, u: ((z + u[0]) % 5,) * 2, 0),
     'cuadmod': lambda s: Mundo([(0, 20, True)], lambda z, u: (z, u[0] ** 2 % 11), 0), 'maxdos': lambda s: Mundo([(0, 9, True)] * 2, lambda z, u: (z, max(u)), 0),
     'prodmod': lambda s: Mundo([(0, 12, True)] * 2, lambda z, u: (z, u[0] * u[1] % 13), 0), 'tabla12': lambda s: tabla(12, 4, s), 'tabla60': lambda s: tabla(60, 4, s),
     'auto4': lambda s: automata(4, 2, 3, s), 'auto12': lambda s: automata(12, 2, 3, s), 'raro': lambda s: Mundo([(0, 30, True)], lambda z, u: (z, 7 if u[0] in (13, 27) else u[0] % 2), 0)}
class Sueno:
    "la ley creida, puesta a hacer de mundo"
    def __init__(s, m, o0): s.m, s.o0 = m, o0
    def reset(s): s.z = s.m.inicia(s.o0); return s.o0
    def step(s, u): o = s.m.predice(s.z, u); s.z = s.m.avanza(s.z, u, o); return o
def igual(ent, sal, ley, r):
    "fraccion de pasos en que la ley predice lo que hace el mundo, en paseos nuevos"
    ok = 0
    for _ in range(20):
        z = ley.inicia(sal.reset())
        for _ in range(12): u = tuple(int(r.integers(a, b + 1)) for a, b, _ in ent); p = ley.predice(z, u); o = sal.step(u); ok += tuple(p) == tuple(o); z = ley.avanza(z, u, o)
    return ok / 240
def vive(mundo, forma, n, sem):
    q = nucleo.PhiCore(lenguajes=LENG, semilla=sem, seg=SEG); q.nuevo(forma); f = nucleo.Fachada(); f.reset, f.step = mundo.reset, mundo.step; q.explora(f, n); return q
LENG = [l for l in nucleo.PhiCore().L if l.aplica(dict(entrada=[(0, 1, True)], salida=['entero']))]   # cargar los lenguajes cuesta mucho mas que vivir: una vez
if __name__ == '__main__':
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 60; k = int(sys.argv[4]) if len(sys.argv) > 4 else 2; r = np.random.default_rng(3)
    for nom in sys.argv[1].split(','):
        w = M[nom](int(sys.argv[2])); q = vive(w, w.forma, n, int(sys.argv[2])); h = q.predictor(); L = nucleo.reproduce
        vis = np.mean([tuple(h.predice(z, u)) == tuple(o) for z, u, o in ((z, u, o) for e in q.E for z, u, o in (lambda e: [(zz, a, b) for (zz, (a, b)) in zip(__import__('itertools').accumulate(e[1:-1], lambda z, x: h.avanza(z, *x), initial=h.inicia(e[0][1])), e[1:])])(e) if len(e) > 1)])
        real = igual(w.forma['entrada'], w, h, r); a = []
        for i in range(k): d = vive(Sueno(h, (0,)), w.forma, n, 1000 + i + 10 * int(sys.argv[2])); a.append(igual(w.forma['entrada'], Sueno(h, (0,)), d.predictor(), r))
        print(f"{nom}|{sys.argv[2]}|{q.estado}|entradas vistas {len({x[0] for e in q.E for x in e[1:]})}|cuadra {vis:.2f}|real {real:.2f}|suenos {' '.join('%.2f' % x for x in a)}|{getattr(q.C[0][3], 'nombre', None)}|{h.texto()[:70]!r}|err {len(q.registro)}", flush=True)
