"""Lenguaje 'fin' y habito de sostener el mando, para PHI CORE. El mundo: un mando elige una de 10000 torsiones; dentro alguien quiere una salida."""
import math, sys, os, importlib.util, itertools
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
s_ = importlib.util.spec_from_file_location('nucleo', os.path.join(AQUI, '..', 'nucleo.py')); N = importlib.util.module_from_spec(s_); s_.loader.exec_module(N)
class ModeloFin:
    def __init__(s, G, V, t): s.G, s.V, s.t = G, V, t; s.bits = math.log2(math.comb(len(V), len(G))) + 6
    def inicia(s, o): return (None, o)
    def avanza(s, z, u, o): return (u, o)
    def _d(s, z, u):
        x = z[1][0]; V, G, t = s.V, s.G, s.t
        if u != z[0]: return {v: t['nuevo'] / len(G) if v in G else (1 - t['nuevo']) / (len(V) - len(G)) for v in V}
        if x in G: return {v: t['dentro'] if v == x else (1 - t['dentro']) / (len(V) - 1) for v in V}
        otros = len(V) - len(G) - 1; q = t['fuera'] if otros else 1.
        return {v: t['repite'] if v == x else (1 - t['repite']) * (q / len(G) if v in G else (1 - q) / otros) for v in V}
    def predice(s, z, u): d = s._d(z, u); return (max(d, key=d.get),)
    def logp(s, z, u, o): return max(-30., math.log(s._d(z, u).get(o[0], 1e-12) + 1e-13))
    def texto(s): return f'alguien ahi dentro busca {sorted(s.G)}: tras torcer {s.t["nuevo"]:.2f}, buscando {s.t["fuera"]:.2f}, se queda {s.t["dentro"]:.2f}'
class Fin:
    nombre = 'fin'
    def aplica(s, f): return f['salida'] == ['entero']
    def ajusta(s, E, f, mem, seg):
        T = [(a, x[0], b, y[0]) for e in E for (a, x), (b, y) in zip(e, e[1:])]; V = sorted({y for *_, y in T} | {x for _, x, *_ in T}); R = []
        if not 2 < len(V) < 9: return []
        for m in range(1, len(V)):
            for G in itertools.combinations(V, m):
                c = {q: [1, 2] for q in ('nuevo', 'dentro', 'repite', 'fuera')}
                def pon(q, si): c[q][0] += si; c[q][1] += 1
                for a, x, b, y in T:
                    if a != b: pon('nuevo', y in G)
                    elif x in G: pon('dentro', y == x)
                    else:
                        pon('repite', y == x)
                        if y != x: pon('fuera', y in G)
                t = {q: a / b for q, (a, b) in c.items()}
                if t['dentro'] > .5 > t['repite']: M = ModeloFin(set(G), V, t); R.append((sum(N.reproduce(M, E)) - M.bits * .69, M))   # quedarse al acertar, irse al fallar
        return [M for _, M in sorted(R, key=lambda r: -r[0])[:4]]
class Hoy(N.PhiCore):
    "el nucleo tal cual, protegido del fallo ya conocido de automatas.py linea 266 (ver 39.md)"
    def _prueba(s):
        try: return super()._prueba()
        except ValueError: s.fallos = getattr(s, 'fallos', 0) + 1; return s._u()
class Sostiene(Hoy):
    "tras torcer, no toca el mando durante r pasos: sin eso el fin no se deja ver"
    r_ = 6
    def _prueba(s):
        e = s.E[-1]; q = len(e) - 1
        return e[-1][0] if q % s.r_ else super()._prueba()
class Mundo:
    forma = dict(entrada=[(0, 9999, True)], salida=['entero']); tol = 0
    def __init__(s, sem, tipo, k=5): s.k, s.tipo, s.sem = k, tipo, sem; s.g = sem % k; s.r = np.random.default_rng([4, sem]); s.reset()
    def reset(s): s.a = int(s.r.integers(s.k)); s.o = int(s.r.integers(s.k)); return (s.o,)
    def step(s, u):
        h = np.random.default_rng([s.sem, u[0]]).permutation(s.k)
        if s.tipo == 'fin': s.a = s.a if s.o == s.g else (s.a + 1) % s.k
        elif s.tipo == 'reflejo': s.a = (s.o + 1) % s.k
        s.o = int(h[s.a]); return (s.o,)
def nota(w, m, sem, r=6, B=20):
    "torsiones nunca vistas, sostenidas r pasos: acierto en todos los pasos y sorpresa media en bits por paso (al azar: 2.32)"
    q = np.random.default_rng([8, sem]); ok = b = 0
    for _ in range(B):
        z = m.inicia(w.reset()); u = (int(q.integers(10000)),)
        for t in range(r): p = m.predice(z, u); o = w.step(u); ok += p == o; b -= max(-30., m.logp(z, u, o)) / math.log(2); z = m.avanza(z, u, o)
    return ok / B / r, b / B / r
if __name__ == '__main__':
    # uso: tipo brazos(ej. 0123) semilla_inicial semilla_final. No se carga continuo.py: tarda 9 s y no se aplica a salidas enteras
    base = []
    for q in ('automatas', 'enteros', 'programas'):
        e = importlib.util.spec_from_file_location('len_' + q, os.path.join(AQUI, '..', 'lenguajes', q + '.py')); m = importlib.util.module_from_spec(e); e.loader.exec_module(m); base += m.LENGUAJES
    B = (('hoy', Hoy, 0), ('sostener', Sostiene, 0), ('sostener+fin', Sostiene, 1), ('fin sin sostener', Hoy, 1)); tipo = sys.argv[1]
    for nom, C, conf in [B[int(c)] for c in sys.argv[2]]:
        for sem in range(int(sys.argv[3]), int(sys.argv[4])):
            w = Mundo(sem, tipo); M = C(base + [Fin()] * conf, semilla=sem, seg=.1); M.nuevo(w.forma); f = N.Fachada(); f.reset, f.step = w.reset, w.step; M.explora(f, 150)
            try: x = nota(w, M.predictor(), sem)
            except ValueError: x = (math.nan, math.nan)
            m = M.predictor(); print(f'{tipo:8s} {nom:17s} semilla {sem} acierto {x[0]:.2f} bits/paso {x[1]:.2f} | {M.estado} | meta real {w.g if tipo == "fin" else "ninguna"} |', m.texto()[:100].replace('\n', ' '), flush=True)
