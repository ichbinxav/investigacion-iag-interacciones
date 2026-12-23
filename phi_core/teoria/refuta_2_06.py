"""Refutacion del 06. uso: activo | pasivo | t1"""
import sys, os, importlib.util, math, itertools as it, numpy as np, time
AQ = os.path.dirname(os.path.abspath(__file__))
def trae(n, f): s = importlib.util.spec_from_file_location(n, os.path.join(AQ, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
d = trae('d6', '06_disfraz.py'); t3 = trae('t3', '06_tres_n.py'); r = np.random.default_rng(2024); q = sys.argv[1]
if q == 'activo':
    # telescopio del autor en grupos y semillas nuevas, y version con la ultima fila gratis: 3(n-1)-1
    mal = 0; tot = 0; dif = set(); mal2 = 0
    for n in range(3, 49):
        for g in t3.abelianos(n):
            for _ in range(3):
                F = d.disfraza(d.grupo(g), r); f = d.Mundo(F, 0, r); T = t3.telescopio(f, n); tot += 1; mal += T is None or not (T == F).all(); dif.add(len(f.v) - 3 * (n - 1))
                # ultima fila sin leer: en cada columna, el simbolo que falta (toda tabla latina)
                U = T.copy(); U[n - 1] = n * (n - 1) // 2 - T[:n - 1].sum(0); mal2 += not (U == F).all() or not any(x == n - 1 and y == 0 for x, y in f.v) or sum(x == n - 1 for x, _ in f.v) != 1
    print('telescopio', tot, 'fallos', mal, 'celdas - 3(n-1):', dif, '| sin leer la ultima fila (3n-4 celdas): fallos', mal2)
    for n in (16, 31, 64, 256): print('n', n, '3(n-1) =', 3 * (n - 1), 'suelo de informacion sin Aut =', round((3 * math.lgamma(n + 1) - 2 * math.log(n)) / math.log(n), 1))
if q == 'pasivo':
    # el rival que falta en la tabla de "preguntas elegidas": el propio metodo pasivo con preguntas al azar
    for n, M in ((16, (80, 100, 120, 165)), (31, (200, 250, 330))):
        for m in M:
            a = []
            for _ in range(12):
                F = d.disfraza(d.grupo(f'Z{n}'), r); f = d.Mundo(F, .1, r); D = np.array([(x, y, f(x, y)) for x, y in r.integers(n, size=(m, 2))]); a.append((d.disfraz(D, n, .4, r)[1] == F).mean())
            print(n, m, 'pasivo al azar', round(np.mean(a), 3), 'exactas', sum(x == 1 for x in a), 'de 12', flush=True)
        for g in ([f'Z{n}'] if n == 31 else ['Z16', 'Z2x2x2x2']):
            Q = []; ok = 0
            for _ in range(40):
                F = d.disfraza(d.grupo(g), r); f = d.Mundo(F, .1, r); T = t3.telescopio(f, n, 3); ok += T is not None and (T == F).all(); Q.append(f.q)
            print('telescopio', g, 'obs', np.mean(Q), 'exactas', ok, 'de 40', flush=True)
if q == 't1':
    # T1 y T2 con dos tablas de orden 7 (Z7 y una latina revuelta): TV exacta por formas de celdas en un plan fijo, por muestreo exhaustivo de alfa,beta parciales
    n = 5; A = d.grupo('Z5'); 
    L = [p for p in it.product(it.permutations(range(5)), repeat=1)]
    B = np.array([[0,1,2,3,4],[1,0,3,4,2],[2,3,4,0,1],[3,4,1,2,0],[4,2,0,1,3]]); assert all(len(set(x)) == 5 for x in B) and all(len(set(x)) == 5 for x in B.T)
    P = np.array(list(it.permutations(range(5)))); pe = 0
    for k in (3, 4, 5, 6):
        w = 0
        for _ in range(12):
            c = r.choice(25, k, False); X, Y = c // 5, c % 5; H = []
            for G in (A, B):
                V = G[P[:, None, X], P[None, :, Y]].reshape(-1, k); e = np.zeros(len(V), int)     # particion de iguales
                for i in range(k): e = e * k + (V == V[:, i:i + 1]).argmax(1)
                H.append(dict(zip(*np.unique(e, return_counts=True))))
            w = max(w, sum(abs(H[0].get(z, 0) - H[1].get(z, 0)) for z in set(H[0]) | set(H[1])) / 2 / len(P) ** 2)
        print('q', k, 'TV peor', round(w, 4), 'cota', round(k * (k - 1) / 8, 3))
