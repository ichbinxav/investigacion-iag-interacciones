"""Lenguaje de piezas para el nucleo y prueba de punta a punta: universo A con tablas 6x6x6, universo B con las mismas piezas y otros nombres."""
import math, os, sys, importlib.util, time
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
def trae(nom, ruta):
    s = importlib.util.spec_from_file_location(nom, ruta); m = importlib.util.module_from_spec(s); src = open(ruta).read()
    exec(compile(src.split('def prueba(')[0], ruta, 'exec'), m.__dict__); return m
busca = trae('casar', os.path.join(D, '05_casar.py')).busca
# ----- lo que se enchufa -----
class MTabla:
    def __init__(s, T, bits, nom): s.T, s.bits, s.nom = T, bits, nom           # T[a,b,:] = probabilidad de cada salida
    def inicia(s, o): return None
    def avanza(s, z, u, o): return None
    def predice(s, z, u): return (int(s.T[u].argmax()),)
    def logp(s, z, u, o): return math.log(s.T[u][o[0]]) if 0 <= o[0] < 6 else -30.
    def texto(s): return s.nom
class Piezas:
    nombre = 'piezas'
    def aplica(s, f): return f['entrada'] == [(0, 5, True)] * 2 and f['salida'] == ['entero']
    def cuenta(s, E): C = np.zeros((6, 6, 6)); [C.__setitem__((*u, o[0]), C[(*u, o[0])] + 1) for e in E for u, o in e[1:] if 0 <= o[0] < 6]; return C
    def ajusta(s, E, f, mem, seg):
        C = s.cuenta(E); g = C.sum((0, 1)) + .5; base = (C + 2 * .1 * g / g.sum()) / (C.sum(2, keepdims=True) + .2); R = [MTabla(base, 0., 'tabla suelta')]
        a, b = np.nonzero(C.sum(2)); v = C[a, b].argmax(1)
        for j, T in enumerate(mem.get('T', [])):
            vis, sol = busca(T, a, b, v, len(a), 300000)                       # todas las colocaciones que encajan
            if sol > 0: R.append(MTabla((vis / sol + .003) / ((vis / sol).sum(2, keepdims=True) + .018), math.log2(len(mem['T'])), f'pieza {j}: {sol} colocaciones'))
        return R[::-1][:8]
    def recuerda(s, m, E, mem):
        C = s.cuenta(E)
        if (C.sum(2) > 0).all(): mem.setdefault('T', []).append(C.argmax(2))   # solo guarda piezas enteras (horizonte)
# ----- prueba -----
class Mundo:
    forma = dict(entrada=[(0, 5, True)] * 2, salida=['entero']); tol = 0
    def __init__(s, T): s.T = T
    def reset(s): return (0,)
    def step(s, u): return (int(s.T[u]),)
    limpio = step
if __name__ == '__main__':
    nuc = trae('nucleo', os.path.join(D, '..', 'nucleo.py')); t0 = time.time(); NS = int(sys.argv[1])
    for n in [int(x) for x in sys.argv[2:]]:
        R = {k: [] for k in ('con piezas', 'sin memoria', 'todas las casillas vistas', 'biblioteca ajena')}
        for sem in range(NS):
            rg = np.random.default_rng([55, sem]); lib = [rg.integers(0, 6, (6, 6)) for _ in range(3)]; otr = [rg.integers(0, 6, (6, 6)) for _ in range(3)]; T = lib[rg.integers(3)]; X = rg.permutation(6)[T[rg.permutation(6)][:, rg.permutation(6)]]
            for k, L in (('con piezas', lib), ('sin memoria', None), ('biblioteca ajena', otr)):
                q = nuc.PhiCore([Piezas()], semilla=sem, memoria=L is not None)
                if L:
                    for A in L: nuc.examina(Mundo(A), q, 300, 1, 1); q.acaba()
                R[k].append((nuc.examina(Mundo(X), q, n, 20, 15)['acierto'], len(q.mem['piezas'].get('T', []))))
                if L is None: C = Piezas().cuenta(q.E); R['todas las casillas vistas'].append((np.mean(np.where(C.sum(2) > 0, C.argmax(2), C.sum((0, 1)).argmax()) == X), 0))   # rival fuerte: usa tambien el tercio guardado
        d = np.array(R['con piezas'])[:, 0] - np.array(R['todas las casillas vistas'])[:, 0]
        print(f'n={n}', {k: round(float(np.mean([x[0] for x in v])), 3) for k, v in R.items()}, f'ganancia sobre todas las casillas vistas {d.mean():+.3f} +- {d.std()/NS**.5:.3f} guardadas', np.mean([x[1] for x in R['con piezas']]), f'{time.time()-t0:.0f}s', flush=True)
