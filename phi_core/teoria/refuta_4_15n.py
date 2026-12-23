"""Refutador 4, resultado 15 dentro del nucleo ACTUAL. Uso: tipo semilla modo[-]. modos: sin, con, auto (enteros+programas+automatas, el rival que faltaba), vec (rival: predecir con filas parecidas, sin inventar variable). '-' = sin vigilancia"""
import sys, os, importlib.util, math
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('e15', os.path.join(AQ, '15_enchufe.py')); e = importlib.util.module_from_spec(s); s.loader.exec_module(e); O = e.O15
class LV:
    bits = 12.
    def __init__(s, x, c, U, V, P): s.x, s.c, s.U, s.V, s.P = x, c, U, V, P
    def inicia(s, o): return tuple(o)
    def avanza(s, z, u, o): return tuple(o)
    def _p(s, z, u): f = z + tuple(u); a, b = s.U[s.x].get(f[s.x]), s.U[s.c].get(f[s.c]); return s.P[a, b] if a is not None and b is not None else s.P[:, b].mean(0) if b is not None else s.P.mean((0, 1))
    def predice(s, z, u): return (s.V[int(s._p(z, u)[:-1].argmax())],)
    def logp(s, z, u, o): p = s._p(z, u); return math.log(p[s.V.index(o[0])] if o[0] in s.V else p[-1])
    def texto(s): return f'vecinos col{s.x} col{s.c}'
class Vec:
    nombre = 'vecinos'
    def aplica(s, f): return True
    def ajusta(s, E, forma, mem, seg):
        F = [tuple(a[1]) + tuple(b[0]) + tuple(b[1]) for g in E for a, b in zip(g, g[1:])]; n = len(F[0]) - 1; U = [{v: i for i, v in enumerate(sorted({f[k] for f in F}))} for k in range(n)]; V = sorted({f[n] for f in F}); R = []
        for x in range(n):
            for c in range(n):
                if x == c or len(U[x]) < 4 or len(U[c]) < 2: continue
                D = np.array([(U[x][f[x]], U[c][f[c]], V.index(f[n])) for f in F]); C = O.vecinos(D, len(U[x]), len(U[c]), len(V) + 1); R.append(LV(x, c, U, V, (C + .05) / (C + .05).sum(2, keepdims=True)))
        return R
if __name__ == '__main__':
    N = e.trae(os.path.join(AQ, '..', 'nucleo.py')); tipo, sems, modo = sys.argv[1], sys.argv[2], sys.argv[3]; vig = modo[-1] != '-'; q = modo.rstrip('-'); fs = ('enteros', 'programas') + (('automatas',) if q == 'auto' else ())
    for sem in map(int, sems.split(',')):
        L = [l for f in fs for l in e.trae(os.path.join(AQ, '..', 'lenguajes', f + '.py')).LENGUAJES] + ([e.Tipos()] if q == 'con' else [Vec()] if q == 'vec' else [])
        a = N.examina(e.U(tipo, sem), N.PhiCore(L, semilla=sem, seg=.3, vigila=vig), 300); print(tipo, sem, modo, '%.3f' % a['acierto'], a['lenguaje'], a['seg'], 's avisos', a['avisos'], a['errores'][-1:], flush=True)
