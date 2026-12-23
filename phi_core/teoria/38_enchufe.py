"""Lenguaje PELDANO para PHI CORE: el mundo muestra una lista (celdas vacias = -1) que crece una celda por paso. '38_enchufe.py ordena,invierte solo|sin|con' lo prueba."""
import os, sys, math, time, importlib.util
A = os.path.dirname(os.path.abspath(__file__))
def trae(f, n): s = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
P = trae(os.path.join(A, '38_peldano.py'), 'peldano')
vivo = lambda o: tuple(c for c in o if c != -1)
class Ley:
    def __init__(s, M, q, D, visto):
        s.M, s.q, s.D = M, q, D; e = len(M[1]); s.bits = e * (q + 1) * math.log2(q) + (e * q + q) * math.log2(e) + 2
        s.K = visto // len(D[0]) - e if D else None        # radio: vale a todo tamano si el paso del mundo usa <= K estados
    def inicia(s, o): return o
    def avanza(s, z, u, o): return o
    def predice(s, z, u):
        v = vivo(z)
        try: w = P.paso(s.M, u[0], v)
        except IndexError: return z
        return (w + (-1,) * len(z))[:len(z)]
    def logp(s, z, u, o): p = s.predice(z, u); return math.log(.999) if p == tuple(o) else max(-30., math.log(.001) - sum(math.log(3) + abs(a - b) * math.log(2) for a, b in zip(p, o)))
    def texto(s): return f'plegado de {len(s.M[1])} estados; ' + (f'todo tamano si el mundo usa <= {s.K} estados por paso' if s.D and s.K > 0 else 'sin garantia de tamano')
class Peldano:
    nombre = 'peldano'
    def aplica(s, f): return len(f['entrada']) == 1 and f['entrada'][0][2] and f['entrada'][0][0] == 0 and len(f['salida']) > 2 and set(f['salida']) == {'entero'}
    def ajusta(s, E, f, mem, seg):
        q = f['entrada'][0][1] + 1; t = time.time(); d = {(vivo(a[1]), b[0][0], vivo(b[1])) for e in E for a, b in zip(e, e[1:])}
        if any(len(o) != len(z) + 1 or any(c < 0 or c >= q for c in z + o) for z, _, o in d): return []
        for e in range(1, 7):
            if time.time() - t > seg / 2: return []
            M = P.aprende(d, e, q)
            if M: return [Ley(M, q, P.certifica(M, q), 0)]   # visto=0: el azar no cubre todos los pares; la garantia pide el examen dirigido
        return []
LENGUAJES = [Peldano()]
if __name__ == '__main__':
    import numpy as np
    N = trae(os.path.join(A, '..', 'nucleo.py'), 'nucleo'); CEL, TAM, OBS = (int(v) for v in (sys.argv[3:] or (24, 12, 120)))
    class Mundo:
        def __init__(s, g, q): s.g, s.q = g, q; s.forma = dict(entrada=[(0, q - 1, True)], salida=['entero'] * CEL)
        def _o(s): v = tuple(s.g(s.x)); return v + (-1,) * (CEL - len(v))
        def reset(s): s.x = []; return s._o()
        def step(s, u): s.x.append(u[0]); return s._o()
    G = {'ordena': sorted, 'invierte': lambda x: x[::-1], 'maximo': lambda x: [max(x[:i+1]) for i in range(len(x))]}
    base = [l for x in N.carga('lenguajes', 'LENGUAJES') for l in x]; r = np.random.default_rng(9)
    for nom, g in [(n, G[n]) for n in sys.argv[1].split(",")]:
        for quien, L in ((sys.argv[2], base * (sys.argv[2] != "solo") + LENGUAJES * (sys.argv[2] != "sin")),):
            t = time.time(); w = Mundo(g, 3); m = N.PhiCore(lenguajes=L, seg=.2, largo=TAM); m.nuevo(w.forma); m.explora(w, OBS); p = m.predictor(); ok = tot = 0
            for _ in range(5):
                z = p.inicia(w.reset())
                for i in range(CEL):
                    u = (int(r.integers(3)),); y = p.predice(z, u); o = w.step(u); z = p.avanza(z, u, o)
                    if i > TAM: ok += tuple(y) == o; tot += 1
            print(nom, quien, f'listas enteras acertadas a tamano {TAM+2}-{CEL}: {ok}/{tot}', m.estado, '|', p.texto()[:90].replace('\n', ' '), m.registro[-2:], '| seg', round(time.time() - t, 1), flush=True)
