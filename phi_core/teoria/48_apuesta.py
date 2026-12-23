"""Apostador: predice transiciones no vistas suponiendo que algun mando deshace a otro. Sin promesas ni pruebas aparte.
Lenguaje 'vuelta' para PHI CORE (cumple CONTRATO.md). con_vuelta=False es la misma tabla sin deshacer (control)."""
import math
class Apuesta:
    def __init__(s): s.v = {}; s.ent = {}; s.f = {}; s.h = {}; s.A = {}
    def expertos(s, y, b): return [(a, s.ent[a, y]) for a in s.A if (a, y) in s.ent]   # a llevo x a y: apuesta b(y)=x
    def elige(s, y, b):
        "(destino, clase, experto). Vista > experto despierto con menos fallos > nada (se queda quieto)"
        if (y, b) in s.v: return s.v[y, b], 'vista', None
        X = s.expertos(y, b)
        if not X: return y, 'nada', None
        a, x = min(X, key=lambda q: (s.f.get((q[0], b), 0), -s.h.get((q[0], b), 0))); return x, 'vuelta', a
    def mira(s, y, b, z):
        if (y, b) in s.v: return
        for a, x in s.expertos(y, b): d = s.h if x == z else s.f; d[a, b] = d.get((a, b), 0) + 1
        s.v[y, b] = z; s.ent.setdefault((b, z), y); s.A[b] = 1
class Modelo:
    def __init__(s, eps, con):
        s.p, s.con = Apuesta(), con; L = {e[0][1] for e in eps}; mal = tot = 0
        for e in eps:
            y = e[0][1]
            for u, z in e[1:]:
                L.add(z)
                if (y, u) in s.p.v: tot += 1; mal += s.p.v[y, u] != z
                s.p.mira(y, u, z); y = z
        s.lo = min(o[0] for o in L); s.M = max(max(o[0] for o in L) - s.lo + 1, 2); s.e = (mal + .5) / (tot + 1.); s.bits = len(s.p.v) * math.log2(len(L) + 1) + 8
    def inicia(s, o): return o
    def avanza(s, z, u, o): return o
    def _q(s, y, u):
        x, c, a = s.p.elige(y, u)
        if c == 'vista': return x, 1 - s.e
        if c == 'vuelta' and s.con: h, f = s.p.h.get((a, u), 0), s.p.f.get((a, u), 0); return x, (h + .5) / (h + f + 1.)
        return y, 1. / s.M
    def predice(s, y, u): return s._q(y, u)[0]
    def logp(s, y, u, o):
        x, p = s._q(y, u); p = min(max(p, 1e-6), 1 - 1e-6)
        if o == x: return math.log(p)
        return math.log((1 - p) * .9 / (s.M - 1)) if s.lo <= o[0] < s.lo + s.M else math.log((1 - p) * .1 / 1000)
    def texto(s):
        P = {b: max(s.p.A, key=lambda a: s.p.h.get((a, b), 0) - s.p.f.get((a, b), 0)) for b in s.p.A}
        return '; '.join(f'{b} deshace {a}: {s.p.h.get((a, b), 0)} si, {s.p.f.get((a, b), 0)} no' for b, a in P.items()) if s.con else 'tabla'
class Vuelta:
    def __init__(s, con=True): s.con = con; s.nombre = 'vuelta' if con else 'tabla'
    def aplica(s, f): return f['salida'] == ['entero'] and all(e for _, _, e in f['entrada']) and math.prod(b - a + 1 for a, b, _ in f['entrada']) <= 64
    def ajusta(s, E, f, mem, seg): return [Modelo(E, s.con)]
LENGUAJES = [Vuelta()]
