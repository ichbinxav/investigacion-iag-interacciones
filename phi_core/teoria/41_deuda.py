"""41. Conservacion de la dificultad. Comprobaciones de T2 (deuda de Kraft), T3 (precio de favorecer)
y T4 (curriculo). Uso: python 41_deuda.py [n_muestra_X4]
Universos: funciones X->{0,1}, |X|=n, codificadas como enteros (bit x = respuesta a x)."""
import sys, math, itertools, random
from functools import lru_cache

def sello(h, H, n):
    "minimo de preguntas que descartan a todos los de H menos h"
    otros = [g for g in H if g != h]
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            m = sum(1 << x for x in S)
            if all((g ^ h) & m for g in otros): return k
    raise ValueError

def arbol_optimo(H, n, peso):
    "min sobre arboles de identificacion de sum_h peso[h]*q(h); devuelve (coste, dict q)"
    @lru_cache(None)
    def c(V, usadas):
        if len(V) <= 1: return (0., ())
        best = None
        for x in range(n):
            if usadas >> x & 1: continue
            A = frozenset(g for g in V if g >> x & 1); B = V - A
            if not A or not B: continue
            ca, qa = c(A, usadas | 1 << x); cb, qb = c(B, usadas | 1 << x)
            tot = ca + cb + sum(peso[g] for g in V)
            if best is None or tot < best[0] - 1e-12: best = (tot, qa + qb + tuple((g, 1) for g in V))
        return best
    tot, pares = c(frozenset(H), 0); q = {h: 0 for h in H}
    for g, k in pares: q[g] += k
    return tot, q

def analiza(H, n):
    cert = {h: sello(h, H, n) for h in H}
    Z = sum(2. ** -cert[h] for h in H); Phi = math.log2(Z); p = {h: 2. ** -cert[h] / Z for h in H}
    _, q = arbol_optimo(H, n, p)
    exceso = sum(p[h] * (q[h] - cert[h]) for h in H)
    kraft = sum(2. ** -q[h] for h in H)
    return Phi, exceso, kraft, cert, q

def bloque_exhaustivo(n, clases):
    viol = 0; iguales = 0; brechas = []; kmax = 0
    for H in clases:
        if len(H) < 2: continue
        Phi, ex, kr, cert, q = analiza(H, n)
        if ex < Phi - 1e-9 or kr > 1 + 1e-9 or any(q[h] < cert[h] for h in H): viol += 1
        if abs(ex - Phi) < 1e-9: iguales += 1
        brechas.append(ex - Phi)
    brechas.sort()
    return viol, iguales, len(brechas), brechas[len(brechas) // 2], brechas[-1], sum(brechas) / len(brechas)

def precio_favorecer(n, H, A, rng):
    "T3: para arboles optimos con pesos al azar sesgados hacia A, comprueba la cota sobre el resto"
    cert = {h: sello(h, H, n) for h in H}; B = [h for h in H if h not in A]
    ZA = sum(2. ** -cert[h] for h in A); ZB = sum(2. ** -cert[h] for h in B); malos = 0; filas = []
    for _ in range(30):
        w = {h: (rng.random() * (50 if h in A else 1)) + 1e-6 for h in H}
        _, q = arbol_optimo(H, n, w)
        e0 = max(q[h] - cert[h] for h in A)
        pB = {h: 2. ** -cert[h] / ZB for h in B}; EB = sum(pB[h] * (q[h] - cert[h]) for h in B)
        cota = math.log2(ZB / (1 - 2. ** -e0 * ZA)) if 2. ** -e0 * ZA < 1 else float('inf')
        if EB < cota - 1e-9: malos += 1
        filas.append((e0, round(EB, 3), round(cota, 3)))
    return malos, sorted(set(filas))[:6]

def familias():
    print('familia            N   D   Phi   exceso_optimo(p)  brecha')
    for N in [4, 8, 16, 32, 64]:
        # umbrales: h_k(x)=1 si x>=k, puntos 0..N-2 ; cert: 2 en el medio, 1 en los extremos
        n = N - 1; H = [sum(1 << x for x in range(k, n)) for k in range(N)]
        if N <= 16:
            Phi, ex, kr, cert, q = analiza(H, n); D = max(q.values())
            print(f'umbrales      {N:5d} {D:3d} {Phi:6.3f} {ex:10.3f}        {ex-Phi:6.3f}')
        else:
            Z = 2 * .5 + (N - 2) * .25; print(f'umbrales      {N:5d}   -  {math.log2(Z):6.3f}   (busqueda binaria: exceso ~ log2 N - 2 = {math.log2(N)-2:.3f})')
    for K in [4, 6, 8, 10]:
        H = [1 << x for x in range(K)]; Phi, ex, kr, cert, q = analiza(H, K); D = max(q.values())
        print(f'llaves        {K:5d} {D:3d} {Phi:6.3f} {ex:10.3f}        {ex-Phi:6.3f}')

def curriculo(rng):
    "T4: predictor no bayesiano (copia la ultima respuesta con prob b; no es intercambiable). Media sobre ordenes >= perdida de la mezcla Q"
    n = 5; peor = 1e9; gana = 0; total = 0; gmax = 0.
    for _ in range(40):
        tabla = [rng.randint(0, 1) for _ in range(n)]
        def perd(orden, b=.55 + .4 * rng.random()):
            u = c = 0; L = 0.; last = 0
            for x in orden:
                p1 = .5 if c == 0 else (b if last else 1 - b); y = tabla[x]; last = y; L -= math.log2(p1 if y else 1 - p1); u += y; c += 1
            return L
        # Q(tabla) = media sobre ordenes de P_orden(tabla): todas las tablas, para normalizar
        ords = list(itertools.permutations(range(n)))
        Ls = [perd(o) for o in ords]; media = sum(Ls) / len(Ls)
        LQ = -math.log2(sum(2 ** -l for l in Ls) / len(Ls))
        peor = min(peor, media - LQ); total += 1; gana += min(Ls) < LQ - 1e-9; gmax = max(gmax, LQ - min(Ls))
    return round(peor, 4), gana, total, round(gmax, 3)

if __name__ == '__main__':
    rng = random.Random(41)
    F3 = list(range(8)); cl3 = [list(c) for k in range(2, 9) for c in itertools.combinations(F3, k)]
    print('X=3 exhaustivo (viol, igualdades, clases, brecha mediana, max, media):', bloque_exhaustivo(3, cl3))
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    cl4 = [rng.sample(range(16), rng.randint(2, 16)) for _ in range(m)]
    print('X=4 muestra   (viol, igualdades, clases, brecha mediana, max, media):', bloque_exhaustivo(4, cl4))
    H = list(range(16)); A = [0, 1, 2, 4, 8]
    print('T3 precio de favorecer (violaciones, ejemplos e0/exceso resto/cota):', precio_favorecer(4, H, A, rng))
    H2 = rng.sample(range(16), 9); print('T3 clase al azar:', precio_favorecer(4, H2, H2[:3], rng))
    familias()
    print('T4 curriculo (min media-LQ >=0 ?, ordenes que ganan a Q, casos):', curriculo(rng))
