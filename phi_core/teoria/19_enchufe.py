"""Cizalla como un lenguaje mas de PHI CORE, y prueba con mundos inventados aqui. Uso: python 19_enchufe.py simbolo|parejas|junto n semilla... (BRAZO=0 solo nucleo, 1 solo con cizalla)"""
import sys, os, math, time, importlib.util
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..'))
import numpy as np, nucleo
_s = importlib.util.spec_from_file_location('ciz', os.path.join(A, '19_cizalla.py')); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
class Partido:                                                                           # --- el enchufe: 19 lineas ---
    nombre = 'cizalla'
    def aplica(s, f): return all(t == 'entero' for t in f['salida']) and 2 <= len(f['entrada']) <= 7 and all(e for *_, e in f['entrada'])
    def ajusta(s, E, f, mem, seg):
        F = [(e[t][1], tuple(e[t + 1][0]), e[t + 1][1]) for e in E for t in range(len(e) - 1)]
        if len(F) < 20 or len({o for o, _, _ in F}) > 400: return []
        c = C.Cizalla().aprende(F); return [Ley(c, F)] if len(c.bloques) > 1 else []
class Ley:
    def __init__(s, c, F):
        s.c, s.n = c, len(F); d = [x[2] for x in F]; s.f = {x: d.count(x) / len(d) for x in set(d)}; s.moda = max(s.f, key=s.f.get)
        s.eps = (len(c.raras) + .5) / (s.n + 1); s.bits = sum(len(T) * math.log2(max(2, len(set(r)))) for _, r, T in c.M) + len(c.V) + 20 * len(c.raras)
    def inicia(s, o): return o
    def avanza(s, z, u, o): return o
    def predice(s, z, u): p = s.c.predice(z, u); return s.moda if p is None else p
    def logp(s, z, u, o):
        p = s.c.predice(z, u); b = .9 * s.f.get(o, 0) + .1 / (len(s.f) + 1) ** 2
        return max(-30., math.log(b if p is None else (1 - s.eps) * (o == p) + s.eps * b))
    def texto(s): return f"{len(s.c.bloques)} mundos independientes; mandos de cada uno {s.c.bloques}; estados {[len(set(r)) for _, r, _ in s.c.M]}; excepciones {len(s.c.raras)}"
class Universo:
    tol = 0
    def __init__(s, sem, modo):
        s.M = C.Mundo(700 + sem, junto=modo == 'junto'); s.par = modo == 'parejas'; s.forma = dict(entrada=[(0, 2, True)] * 4, salida=['entero'] * (2 if s.par else 1)); s.o = s.M.q[0]
    def ve(s, o): return tuple(int(x) for x in s.M.dec(o)) if s.par else (o,)
    def reset(s): s.o = s.M.q[0]; return s.ve(s.o)
    def limpio(s, u): return s.ve(s.M.paso(s.o, tuple(u)))
    def step(s, u): s.o = s.M.paso(s.o, tuple(u)); return s.ve(s.o)
if __name__ == '__main__':
    modo, n, brazo = sys.argv[1], int(sys.argv[2]), os.environ.get('BRAZO', '01'); L = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x]
    for sem in map(int, sys.argv[3:]):
        for nom, K in [(('nucleo', L), ('nucleo+cizalla', L + [Partido()]))[int(b)] for b in brazo]:
            r = nucleo.examina(Universo(sem, modo), nucleo.PhiCore(lenguajes=K, semilla=sem, seg=.4), n=n); print(f"{modo} n={n} mundo {sem} {nom:15s} acierto {r['acierto']:.3f} {r['estado']:9s} {r['lenguaje']} cpu {r['seg']} | {r['ley'][:110]}", r['errores'] or '', flush=True)
