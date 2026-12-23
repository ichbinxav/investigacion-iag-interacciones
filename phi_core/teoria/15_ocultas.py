"""Inventar variables: h(x) = tipo oculto de la cosa x, con y = g[h(x), contexto]. Ajuste, y experimentos 1 a 4 (argumento: numero)."""
import math, sys, itertools as it
import numpy as np
from numba import njit
@njit(cache=False)
def evid(C, a):
    k, m, q = C.shape; s = 0.
    for i in range(k):
        for c in range(m):
            t = 0.
            for y in range(q):
                if C[i, c, y] > 0: s += math.lgamma(C[i, c, y] + a) - math.lgamma(a); t += C[i, c, y]
            if t > 0: s -= math.lgamma(t + a * q) - math.lgamma(a * q)
    return s
@njit(cache=False)
def tipos(D, n, m, q, k, G0, a, semilla, vueltas, intentos):
    "D: filas (x, c, y). G0: cuentas previas (k,m,q), ceros si no hay memoria. Devuelve asignacion y log evidencia"
    np.random.seed(semilla); orden = np.argsort(D[:, 0]); D = D[orden]; ini = np.zeros(n + 1, np.int64)
    for f in D: ini[f[0] + 1] += 1
    ini = np.cumsum(ini); mejor = -1e18; mh = np.zeros(n, np.int64); base = evid(G0, a)
    for _ in range(intentos):
        C = G0.copy(); h = np.full(n, -1)
        for v in range(vueltas):
            T = max(0., 1.5 * (1 - v / (vueltas * .7))); cambio = False
            for x in np.random.permutation(n):
                A = ini[x]; B = ini[x + 1]
                if A == B: continue
                if h[x] >= 0:
                    for r in range(A, B): C[h[x], D[r, 1], D[r, 2]] -= 1
                b = -1e18; bi = 0
                for i in range(k):
                    s = 0.
                    for r in range(A, B): z = C[i, D[r, 1]]; s += math.log((z[D[r, 2]] + a) / (z.sum() + a * q))
                    if T > 0: s -= T * math.log(-math.log(np.random.random() + 1e-300) + 1e-300)
                    if s > b: b = s; bi = i
                if bi != h[x]: cambio = True
                h[x] = bi
                for r in range(A, B): C[bi, D[r, 1], D[r, 2]] += 1
            if T == 0 and not cambio: break
        s = evid(C, a) - base
        if s > mejor: mejor = s; mh = h.copy()
    return mh, mejor
def solo(D, n, m, q, a=.05): I = np.zeros((n, m, q)); np.add.at(I, tuple(np.asarray(D).T), 1); return evid(I, a)
def ajusta(D, n, m, q, kmax=8, a=.05, semilla=0, G0=None, vueltas=40, intentos=6):
    "elige cuantos tipos por evidencia: cada cosa paga log k por su nombre. Devuelve (h, G, ganancia sobre 'cada cosa es un mundo', k)"
    D = np.asarray(D, np.int64); nx = len(set(D[:, 0])); I = np.zeros((n, m, q)); np.add.at(I, tuple(D.T), 1); solo = evid(I, a); mejor = None
    for k in range(1, kmax + 1):
        G = np.zeros((k, m, q))
        if G0 is not None: j = min(k, len(G0)); G[:j] = G0[:j]
        h, s = tipos(D, n, m, q, k, G, a, semilla, vueltas, intentos); s -= nx * math.log(k) + math.log(kmax)
        if mejor is None or s > mejor[2]: np.add.at(G, (h[D[:, 0]], D[:, 1], D[:, 2]), 1); mejor = (h, G, s, k)
    h, G, s, k = mejor; return h, G, s - solo, k
def creencia(D, h, G, a=.05):
    "de que tipo es cada cosa, con su duda: P(tipo | lo visto de ella), quitando sus propias cuentas para no darse la razon a si misma"
    D = np.asarray(D); k, m, q = G.shape; t = np.bincount(h[h >= 0], minlength=k) + .5; W = np.tile(t / t.sum(), (len(h), 1))
    for x in set(D[:, 0]):
        d = D[D[:, 0] == x]; C = G.copy(); np.add.at(C, (h[x], d[:, 1], d[:, 2]), -1); P = (C + a) / (C.sum(2, keepdims=True) + a * q); l = np.log(P[:, d[:, 1], d[:, 2]]).sum(1) + np.log(t); W[x] = np.exp(l - l.max()); W[x] /= W[x].sum()
    return W
def vecinos(D, n, m, q, a=.05):
    "rival: cada cosa predice con las filas de las demas, pesadas por lo bien que casan con lo suyo. No inventa nada"
    C = np.zeros((n, m, q)); np.add.at(C, tuple(np.asarray(D).T), 1); P = (C + a) / (C.sum(2, keepdims=True) + a * q); W = np.einsum('xcy,zcy->xz', C, np.log(P)); W -= W.max(1, keepdims=True)
    return np.einsum('xz,zcy->xcy', np.exp(W), C) + 1e3 * C
def media_col(D, n, m, q):
    C = np.zeros((n, m, q)); np.add.at(C, tuple(np.asarray(D).T), 1); return C.sum(0)[None] * 1e-3 + C
def mundo(r, n, m, k, q):
    while 1:
        g = r.integers(0, q, (k, m))
        if len({tuple(f) for f in g}) == k: return g, np.r_[np.arange(k), r.integers(0, k, n - k)]
def exp1():
    print('acierto en casillas NO vistas; n=40 cosas, m=12 contextos, k=4 tipos, q=5 valores (480 casillas), 20 mundos'); 
    for ruido in (0., .1):
        for N in SOLO or (80, 120, 160, 200, 300):
            R = []
            for w in range(20):
                r = np.random.default_rng([15, w]); g, h = mundo(r, 40, 12, 4, 5); F = g[h]; X = r.integers(0, 40, N); C = r.integers(0, 12, N); Y = F[X, C].copy(); z = r.random(N) < ruido; Y[z] = r.integers(0, 5, z.sum()); D = np.c_[X, C, Y]
                v = np.zeros((40, 12), bool); v[X, C] = True; q = ~v; hh, G, s, k = ajusta(D, 40, 12, 5, semilla=w); O = np.zeros((4, 12, 5)); np.add.at(O, (h[X], C, Y), 1)
                R.append([(P.argmax(2) == F)[q].mean() for P in (media_col(D, 40, 12, 5), vecinos(D, 40, 12, 5), G[hh], O[h])] + [k, s > 0])
            R = np.array(R, float); print(f'ruido {ruido} N {N}: columna {R[:,0].mean():.3f} vecinos {R[:,1].mean():.3f} TIPOS {R[:,2].mean():.3f} techo(sabe h) {R[:,3].mean():.3f} | k medio {R[:,4].mean():.1f} crea {R[:,5].mean():.2f} | gana/pierde a vecinos {(R[:,2]>R[:,1]+1e-9).sum()}/{(R[:,2]<R[:,1]-1e-9).sum()}', flush=True)
def dianas(g):
    k, m = g.shape; return [next(len(c) for t in range(m + 1) for c in it.combinations(range(m), t) if all((g[i][list(c)] != g[j][list(c)]).any() for j in range(k) if j != i)) for i in range(k)]
def pregunta(F, r, extra=0):
    "lee entera la primera de cada tipo; a las demas, solo lo que distingue entre tipos ya conocidos, y 'extra' preguntas de control"
    T, coste, P = [], 0, np.zeros_like(F)
    for x in r.permutation(len(F)):
        viv = list(range(len(T))); vis = {}; ex = extra
        while T and viv and len(vis) < F.shape[1]:
            q = [c for c in range(F.shape[1]) if c not in vis]
            if len(viv) > 1: c = min(q, key=lambda c: max(np.bincount([T[i][c] for i in viv])))
            elif ex > 0: c = r.choice(q); ex -= 1
            else: break
            vis[c] = F[x, c]; viv = [i for i in viv if T[i][c] == vis[c]]
        if not viv: coste += F.shape[1]; T.append(F[x]); P[x] = F[x]
        else: coste += len(vis); P[x] = T[viv[0]]
    return coste, (P == F).mean(), len(T)
def exp2():
    print('casillas para saberlo todo eligiendo que mirar; m=12, k=4, q=5, sin ruido, 50 mundos. cota inferior y superior del teorema B')
    for n in SOLO or (20, 40, 160, 640):
        for q in (2, 5):
            R = {e: [] for e in (0, 1, 2, 3)}; B = []
            for w in range(50):
                r = np.random.default_rng([152, w]); g, h = mundo(r, n, 12, 4, q); d = dianas(g); c = np.bincount(h, minlength=4); B.append((sum(max(12, a * b) for a, b in zip(c, d)), 48 + sum((a - 1) * b for a, b in zip(c, d))))
                for e in R: R[e].append(pregunta(g[h], np.random.default_rng([w, e]), e))
            print(f'n {n} q {q}: todas {12*n} | cotas {np.mean(B,0)[0]:.0f}-{np.mean(B,0)[1]:.0f} | ' + ' | '.join(f'control {e}: coste {np.mean([a[0] for a in v]):.0f} acierto {np.mean([a[1] for a in v]):.3f} exactos {np.mean([a[1]==1 for a in v]):.2f}' for e, v in R.items()), flush=True)
def exp3():
    print('falsas alarmas: tablas al azar SIN tipos, n=40 m=12 q=5, 60 mundos por fila. cota de Markov: P(ganancia>s) <= e^-s')
    for N in (80, 160, 300, 480):
        s = []
        for w in range(60):
            r = np.random.default_rng([153, w]); F = r.integers(0, 5, (40, 12)); X, C = r.integers(0, 40, N), r.integers(0, 12, N); s.append(ajusta(np.c_[X, C, F[X, C]], 40, 12, 5, semilla=w, intentos=3)[2])
        print(f'N {N}: crea en {np.mean(np.array(s)>0):.2f}; ganancia media {np.mean(s):.1f}, maxima {max(s):.1f}', flush=True)
def exp4():
    print('concepto heredado: g viene de otro universo, cosas nuevas (n=40, m=12, k=4, q=5), 20 mundos; acierto en no vistas')
    for N in SOLO or (40, 60, 80, 120, 160):
        R = []
        for w in range(20):
            r = np.random.default_rng([154, w]); g, h = mundo(r, 40, 12, 4, 5); mal, _ = mundo(r, 40, 12, 4, 5); F = g[h]
            def D(n): X, C = r.integers(0, 40, n), r.integers(0, 12, n); return X, C
            h0 = r.integers(0, 4, 40); X, C = D(300); G = ajusta(np.c_[X, C, g[h0][X, C]], 40, 12, 5, semilla=w)[1]; X, C = D(300); M = ajusta(np.c_[X, C, mal[h0][X, C]], 40, 12, 5, semilla=w)[1]
            X, C = D(N); d = np.c_[X, C, F[X, C]]; v = np.ones((40, 12), bool); v[X, C] = False; f = []
            for G0 in (None, G, M): hh, Q, s, _ = ajusta(d, 40, 12, 5, semilla=w, G0=G0); f += [(Q[hh].argmax(2) == F)[v].mean(), s]
            f.append(f[2] if f[3] > f[1] else f[0]); f.append(f[4] if f[5] > f[1] else f[0]); R.append(f)
        R = np.array(R).mean(0); print(f'N {N}: de cero {R[0]:.3f} | g buena {R[2]:.3f}, con eleccion por evidencia {R[6]:.3f} | g equivocada {R[4]:.3f}, con eleccion {R[7]:.3f}', flush=True)
SOLO = tuple(int(a) for a in sys.argv[2:]) if __name__ == '__main__' else ()      # para trocear: python 15_ocultas.py 1 80 120
if __name__ == '__main__': [exp1, exp2, exp3, exp4][int(sys.argv[1]) - 1]()
