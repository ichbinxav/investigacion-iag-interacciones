"""01, segunda parte: el ansia (theta) se puede cambiar sobre la marcha sin perder la garantia.
uso: 01_ansia.py garantia | tarde | experimento 0..3 | bolsa"""
import sys, os, importlib.util, itertools, numpy as np
e = importlib.util.spec_from_file_location('peaje01', os.path.join(os.path.dirname(os.path.abspath(__file__)), '01_peaje.py'))
P = importlib.util.module_from_spec(e); e.loader.exec_module(P)

def quiere(c, n, th):
    "piezas que la regla con ansia th tendria ya: la del peaje con los usos divididos por th"
    m = {k: x / th for k, x in n.items()}; B = P.precio(c, P.opt_dual(c, list(m.values()))[1]); return {k for k, x in m.items() if x >= B}
class Fija(P.Regla):
    th = 1.
    def decide(s, i, w):
        for k in sorted(quiere(s.c, s.n, s.th) - s.L, key=lambda k: -s.n[k]): s.compra(k)
class Aprende(P.Regla):
    "sigue al ansia que habria salido mas barata hasta ahora; todas se simulan gratis, porque solo dependen de los usos"
    TH = (1., .5, .25)
    def __init__(s, c): super().__init__(c); s.sombra = {t: [set(), 0.] for t in s.TH}; s.th = 1.
    def elige(s): return min(s.TH, key=lambda t: s.sombra[t][1] + P.gamma(s.c, len(s.sombra[t][0])))
    def decide(s, i, w):
        for t, x in s.sombra.items():
            x[0] |= quiere(s.c, s.n, t); x[1] += w * (i not in x[0])
        s.th = s.elige()
        for k in sorted(quiere(s.c, s.n, s.th) - s.L, key=lambda k: -s.n[k]): s.compra(k)
class Azar(Aprende):                       # el peor consejero: ansia al azar en cada paso
    r = np.random.default_rng(5)
    def elige(s): return s.TH[s.r.integers(3)]

def garantia(T=6):
    n = mal = anid = 0; peor = {'aprende': 0, 'azar': 0}
    for c in [c for c in itertools.product(range(5, -1, -1), repeat=3) if c[0] >= c[1] >= c[2] and c[0] > 0]:
        for q in P.sucesiones(T):
            R = {'aprende': Aprende(c), 'azar': Azar(c)}
            for i in q:
                for k, r in R.items():
                    r.paso(i); O = P.opt_bruto(c, list(r.n.values())); n += 1
                    mal += (r.renta > O) + (r.inv > 4 * O)
                    if O: peor[k] = max(peor[k], r.total / O)
                Q = [quiere(c, r.n, t) for t in (1., .5, .25)]; anid += not (Q[0] <= Q[1] <= Q[2])
    print('comprobaciones', n, 'violaciones de la garantia', mal, 'fallos de anidamiento', anid, 'peor razon', peor, 'cota 5')

def dual_rapido(c, n):
    "lo mismo que opt_dual, con numpy"
    d = len(n); B = np.array([P.precio(c, j) for j in range(d + 1)], float); G = np.concatenate([[0.], np.cumsum(B)[:-1]])
    V = G - np.arange(d + 1) * B + np.minimum(B[:, None], np.asarray(n, float)[None]).sum(1); m = V.min(); return m, int(np.nonzero(V <= m + 1e-9)[0][-1])
def experimento(T=240, S=20):
    P.opt_dual = dual_rapido
    F = lambda t: type('F', (Fija,), dict(th=t))
    RR = dict(peaje=P.Peaje, ansia_1_2=F(.5), ansia_1_4=F(.25), aprende=Aprende, bolsa=P.Bolsa, siempre=P.Siempre, segunda=P.Segunda)
    cs = {'plana 12': (12.,), 'plana 40': (40.,), 'aprende 1/k': tuple(24 / (1 + k) + 1 for k in range(60)), 'peaje 60 y luego 2': (60., 2.)}
    todo = {k: [] for k in RR}; print('| curva | flujo | ' + ' | '.join(RR) + ' |')
    for nc, c in [list(cs.items())[int(sys.argv[2])]]:
        for f in ('zipf', 'cola larga', 'pocas', 'deriva'):
            A = {k: [] for k in RR}
            for s in range(S):
                r = np.random.default_rng([2, s]); q = P.flujo(f, r, T); w = r.integers(1, 4, T)
                for k, K in RR.items():
                    R = K(c); [R.paso(int(i), int(a)) for i, a in zip(q, w)]; A[k].append(R.total / P.opt_bruto(c, list(R.n.values())))
            for k in A: todo[k] += A[k]
            print(f'| {nc} | {f} | ' + ' | '.join(f'{np.mean(a):.2f} ({max(a):.2f})' for a in A.values()) + ' |', flush=True)
    print('| todo | | ' + ' | '.join(f'{np.mean(a):.2f} ({max(a):.2f})' for a in todo.values()) + ' |')

def tarde(T=6):
    "si el uso que dispara el invento tambien se paga (primero se resuelve el universo y luego se saca la pieza). Y precios mal estimados"
    n = mal = mal2 = 0; peor = 0; cs = [c for c in itertools.product(range(5, 0, -1), repeat=3) if c[0] >= c[1] >= c[2]]
    for c in cs:
        for q in P.sucesiones(T):
            R = P.Peaje(c); extra = 0; S = P.Peaje(tuple(2 * x for x in c))        # S decide con precios el doble de los reales
            for i in q:
                a = i in R.L; R.paso(i); S.paso(i); extra += (not a) and (i in R.L); O = P.opt_bruto(c, list(R.n.values())); n += 1
                mal += R.total + extra > 3 * O; peor = max(peor, (R.total + extra) / O); mal2 += S.renta + P.gamma(c, len(S.L)) > 3 * O
    print('comprobaciones', n, 'violaciones de 3:', mal, 'peor', peor, '| precios al doble, violaciones de b(1+1/a)=3:', mal2)
def bolsa():
    "adversario contra la bolsa: ronda entre las piezas que aun no ha inventado"
    for C, N in ((5, 20), (20, 40), (40, 80)):
        for K in ('bolsa', 'peaje'):
            R = P.REGLAS[K]((C,)); i = 0; peor = 0
            for t in range(N * C * 2):
                q = [k for k in range(N) if k not in R.L]
                if not q: break
                R.paso(min(q, key=lambda k: R.n.get(k, 0))); peor = max(peor, R.total / P.opt_dual((C,), list(R.n.values()))[0])
            print('precio', C, 'piezas', N, K, f'{peor:.2f}')
if __name__ == '__main__': globals()[sys.argv[1]]()
