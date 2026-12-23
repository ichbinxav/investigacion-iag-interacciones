"""01: regla del peaje. Cuando inventar una pieza si inventar abarata los inventos siguientes.
uso: 01_peaje.py exhaustivo | experimento | generalidad"""
import sys, itertools, numpy as np
from fractions import Fraction as F

def precio(c, k): return c[min(k, len(c) - 1)]
def gamma(c, m): return sum(precio(c, k) for k in range(m))
def opt_bruto(c, n):                       # definicion: mejor conjunto de piezas a toro pasado
    v = sorted(n, reverse=True); return min(gamma(c, m) + sum(v[m:]) for m in range(len(v) + 1))
def opt_dual(c, n):                        # lema 1; devuelve (valor, mayor j que lo alcanza)
    b = None; G = 0
    for j in range(len(n) + 1):
        B = precio(c, j); V = G - j * B + sum(min(x, B) for x in n)
        if b is None or V <= b[0]: b = (V, j)
        G += B
    return b

class Regla:
    def __init__(s, c): s.c, s.n, s.L, s.renta, s.inv = c, {}, set(), 0, 0
    def compra(s, i): s.inv += precio(s.c, len(s.L)); s.L.add(i)
    def paso(s, i, w=1):
        s.n[i] = s.n.get(i, 0) + w; s.decide(i, w)
        if i not in s.L: s.renta += w
    @property
    def total(s): return s.renta + s.inv
class Peaje(Regla):
    def decide(s, i, w):
        B = precio(s.c, opt_dual(s.c, list(s.n.values()))[1])
        for k in [k for k, x in s.n.items() if x >= B and k not in s.L]: s.compra(k)
class PorPieza(Regla):                     # alquilar o comprar, pieza a pieza, con el precio de hoy
    def decide(s, i, w):
        if i not in s.L and s.n[i] >= precio(s.c, len(s.L)): s.compra(i)
class Bolsa(Regla):                        # bolsa comun: lo gastado sin pieza paga la mas usada
    b = 0
    def decide(s, i, w):
        if i in s.L: return
        s.b += w
        while s.b >= precio(s.c, len(s.L)):
            q = [k for k in s.n if k not in s.L]
            if not q: break
            s.b -= precio(s.c, len(s.L)); s.compra(max(q, key=lambda k: s.n[k]))
class Nunca(Regla):
    def decide(s, i, w): pass
class Siempre(Regla):
    def decide(s, i, w):
        if i not in s.L: s.compra(i)
class Segunda(Regla):                      # inventar al segundo uso
    k = 2
    def decide(s, i, w):
        if i not in s.L and s.n[i] >= 2 * w: s.compra(i)
REGLAS = dict(peaje=Peaje, por_pieza=PorPieza, bolsa=Bolsa, nunca=Nunca, siempre=Siempre, segunda=Segunda)

def sucesiones(T):                         # todas, salvo cambiar los nombres (primera aparicion en orden)
    def r(p, m):
        if len(p) == T: yield p; return
        for x in range(m + 1): yield from r(p + (x,), max(m, x + 1))
    yield from r((), 0)

def exhaustivo(T=6, tope=5, largo=3):
    curvas = [c for c in itertools.product(range(tope, -1, -1), repeat=largo) if all(a >= b for a, b in zip(c, c[1:])) and c[0] > 0]
    n = mal = 0; peor = {k: (F(0), None) for k in ('peaje', 'por_pieza', 'bolsa')}; exc = F(-9)
    for c in curvas:
        for q in sucesiones(T):
            R = {k: REGLAS[k](c) for k in peor}; j0 = 0
            for t, i in enumerate(q):
                for r in R.values(): r.paso(i)
                p = R['peaje']; v = list(p.n.values()); O = opt_bruto(c, v); D, j = opt_dual(c, v); n += 1
                mal += (O != D) + (j < j0) + (p.renta > O) + (p.inv > O); j0 = j
                if O > 0:
                    exc = max(exc, F(p.total, O) - (2 - F(1, c[0])))
                    for k, r in R.items():
                        x = F(r.total, O)
                        if x > peor[k][0]: peor[k] = (x, (c, q[:t + 1]))
                elif p.total > 0: mal += 1
    print(f'curvas {len(curvas)}, prefijos comprobados {n}, violaciones {mal}')
    for k, (x, e) in peor.items(): print(k, 'peor razon', x, float(x), 'en', e)
    print('max de razon - (2 - 1/c0):', exc)

def flujo(tipo, r, T):
    if tipo == 'zipf': return list(r.zipf(1.6, T))
    if tipo == 'cola larga': return list(r.integers(0, T // 3, T))
    if tipo == 'pocas': return list(r.integers(0, 6, T))
    if tipo == 'deriva': return [int(t // 40) * 1000 + int(r.integers(0, 8)) for t in range(T)]
def experimento(T=240, S=40):
    cs = {'plana 12': (12.,), 'aprende 1/k': tuple(24 / (1 + k) + 1 for k in range(60)), 'peaje 60 y luego 2': (60., 2.)}
    print('coste / optimo a toro pasado: media (peor) de', S, 'semillas'); print('| curva | flujo | ' + ' | '.join(REGLAS) + ' |')
    todo = {k: [] for k in REGLAS}
    for nc, c in cs.items():
        for f in ('zipf', 'cola larga', 'pocas', 'deriva'):
            A = {k: [] for k in REGLAS}
            for s in range(S):
                r = np.random.default_rng([1, s]); q = flujo(f, r, T); w = r.integers(1, 4, T)
                for k, K in REGLAS.items():
                    R = K(c)
                    for i, a in zip(q, w): R.paso(int(i), int(a))
                    A[k].append(R.total / opt_bruto(c, list(R.n.values())))
            for k in A: todo[k] += A[k]
            print(f'| {nc} | {f} | ' + ' | '.join(f'{np.mean(a):.2f} ({max(a):.2f})' for a in A.values()) + ' |', flush=True)
    print('| todo | | ' + ' | '.join(f'{np.mean(a):.2f} ({max(a):.2f})' for a in todo.values()) + ' |')
    print('trampa: N piezas, 11 usos cada una, curva 12 y luego 0')
    for N in (5, 20, 80):
        o = []
        for k in ('peaje', 'por_pieza', 'bolsa'):
            R = REGLAS[k]((12, 0)); [R.paso(i) for i in range(N) for _ in range(11)]; o.append(f'{k} {R.total / opt_bruto((12, 0), list(R.n.values())):.2f}')
        print(N, o)

def generalidad(A=6):
    "teorema 3: N generalizaciones rivales. Regla: comprar la que mas renta propia lleva acumulada al llegar a A"
    for N in (2, 4, 8, 16):
        viva = set(range(N)); pago = 0; cr = [0] * N; ped = 0
        while viva:
            for g in viva: cr[g] += 1
            ped += 1; g = max(viva, key=lambda g: cr[g])
            if cr[g] >= A: pago += A; viva.discard(g)      # el adversario deja de pedir lo que g cubre
            else: pago += 1
        print(f'N={N} pagado {pago} optimo {min(A, ped)} razon {pago / min(A, ped):.2f} cota {N}')
if __name__ == '__main__': globals()[sys.argv[1]]()
