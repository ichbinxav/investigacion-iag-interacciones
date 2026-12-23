"""Refutacion 19. t6: contraejemplo de 10 estados comprobado con cierre propio. conjetura: T50/(N raiz(2m)) con N fijo y m creciente. ruido: ruido suelto (no casillas fijas). casi: mundos con estructura que NO se parten."""
import sys, os, time, importlib.util, itertools as it
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('c19', os.path.join(A, '19_cizalla.py')); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
def cierre(D, n, U, S):
    c = list(range(n)); cambia = True
    while cambia:
        cambia = False; v = {}
        for o in range(n):
            for u in U:
                k = (c[o], tuple(u[i] for i in S)); d = c[D[o, u]]
                if k in v and v[k] != d: a, b = v[k], d; c = [a if x == b else x for x in c]; cambia = True; break
                v[k] = d
            if cambia: break
    return c
def corta(D, n, U, p, S): return len(set(zip(cierre(D, n, U, S), cierre(D, n, U, [i for i in range(p) if i not in S])))) == n
q = sys.argv[1]; t0 = time.time()
if q == 't6':
    U = list(it.product((0, 1), repeat=3)); o, p, qq, s_, r = range(5); par = {5: (o, p, 1), 6: (p, qq, 2), 7: (qq, s_, 1), 8: (s_, r, 2), 9: (o, r, 0)}
    D = {(e, u): 5 if e < 5 else par[e][u[par[e][2]]] for e in range(10) for u in U}
    print({S: corta(D, 10, U, 3, S) for S in ((0, 1), (0, 2), (0,), (1,), (2,))})
    F = {u: min(u, tuple(1 - a for a in u)) for u in U}; print('T7: en cada etiqueta aparece u_i=0 y u_i=1 (no hay corte):', all({u[i] for u in U if F[u] == e} == {0, 1} for e in set(F.values()) for i in range(3)))
elif q == 'conjetura':
    for v in map(int, sys.argv[2:]):
        R, Z = [], []
        for sem in range(5):
            M = C.Mundo(900 + sem, n=(3, 3), por=2, v=v); F = M.camina(9000, np.random.default_rng([1, sem])); G = M.camina(200, np.random.default_rng([2, sem])); N = len({a for a, *_ in F})
            for J, cl in ((R, lambda: C.Cizalla(rotas=0)), (Z, lambda: C.Oraculo(M.P))):
                T = 20
                while T < 9000 and C.prueba(M, F[:T], G, cl()) < .5: T = int(T * 1.25) + 1
                J.append(T / (N * (2 * v * v) ** .5))
        print(f'3x3 m={v*v}: cociente cizalla {np.median(R):.2f}, oraculo que sabe el corte {np.median(Z):.2f}  seg {time.time()-t0:.0f}', flush=True)
elif q == 'ruido':
    for e in map(float, sys.argv[2:]):
        for T in (300, 800):
            R = []
            for sem in range(6):
                M = C.Mundo(500 + sem); r = np.random.default_rng([1, sem]); G = M.camina(300, np.random.default_rng([2, sem])); F = []; o = M.q[0]
                for t in range(T):
                    if t % 12 == 0: o = M.q[0]
                    u = tuple(int(x) for x in r.integers(0, 3, 4)); d = M.paso(o, u)
                    if r.random() < e: d = int(r.integers(M.N))
                    F.append((o, u, d)); o = d
                c = C.Cizalla(); R.append([C.prueba(M, F, G, C.Tabla()), C.prueba(M, F, G, C.Elige(False)), C.prueba(M, F, G, c), len(c.bloques) > 1])
            print('ruido suelto', e, 'T', T, 'tabla/elige/cizalla/ve corte', np.round(np.mean(R, 0), 3), flush=True)
else:
    fam = {'suma mod 25': lambda T, o, u: (o + 3 * u[0] + u[1] + 7 * u[2] + 5 * u[3]) % 25, 'cascada (a mueve b)': lambda T, o, u: T[0][o // 5, u[0], u[1]] * 5 + (T[1][o % 5, u[2], u[3]] + o // 5) % 5, 'partido salvo una combinacion de mandos (1/81)': lambda T, o, u: (T[0][o // 5, u[0], u[1]] * 5 + T[1][o % 5, u[2], u[3]] + (7 if u == (0, 0, 0, 0) else 0)) % 25}
    for nom, f in fam.items():
        for T in (120, 300, 800):
            R = []
            for sem in range(6):
                r = np.random.default_rng([7, sem]); TT = r.integers(0, 5, (2, 5, 3, 3)); b = r.permutation(25); ib = np.argsort(b)
                def cam(m, r):
                    F = []; o = 0
                    for t in range(m):
                        o = 0 if t % 12 == 0 else o; u = tuple(int(x) for x in r.integers(0, 3, 4)); d = int(f(TT, o, u)); F.append((int(b[o]), u, int(b[d]))); o = d
                    return F
                F, G = cam(T, np.random.default_rng([1, sem])), cam(300, np.random.default_rng([2, sem])); c = C.Cizalla().aprende(F); P = [c.predice(o, u) for o, u, _ in G]; R.append([np.mean([p == d for p, (_, _, d) in zip(P, G)]), np.mean([p not in (None, d) for p, (_, _, d) in zip(P, G)]), len(c.bloques) > 1])
            print(f'{nom:48s} T={T} acierto {np.mean(R,0)[0]:.3f} falsas {np.mean(R,0)[1]:.3f} dice corte {np.mean(R,0)[2]:.2f}', flush=True)
