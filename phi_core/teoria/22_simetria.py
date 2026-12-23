"""22. Censo de diferencias: descubrir traslaciones y = f(x) -> f(x+a) = f(x)+b con pocos datos, y usarlas para transportar observaciones.
Funciones sin memoria x en la caja {0..K-1}^d (traslaciones parciales, sin modulo), y entera.
Rivales: TABLA (lo visto, si no la moda), VECINO (lo visto, si no el vecino visto mas cercano). ORACULO: conoce la red de simetrias.
Uso: python 22_simetria.py [semillas]"""
import sys, math, itertools as it
from collections import Counter, defaultdict
import numpy as np

def canon(d, e):
    "una diferencia y su opuesta son la misma simetria: se guarda la que empieza en positivo"
    for v in d:
        if v: return (d, e) if v > 0 else (tuple(-w for w in d), -e)
    return d, e

def censo(X, Y, rho=.05, umbral=4.):
    """X: lista de casillas vistas (sin repetir), Y: sus salidas. Devuelve {a: b} aceptadas.
    Puntuacion MDL de (a,b): suma por pareja de log2 [((1-rho)[e=b] + rho p0(e)) / p0(e)] - log2(#diferencias) - [b!=0] log2(#valores de e).
    p0 = reparto de e sobre TODAS las parejas (el azar que habria sin simetria)."""
    X = np.array(X); Y = np.array(Y); n = len(X)
    if n < 3: return {}
    i, j = np.triu_indices(n, 1); D = X[j] - X[i]; E = Y[j] - Y[i]
    s = np.sign(D[np.arange(len(D)), (D != 0).argmax(1)]); D = D * s[:, None]; E = E * s
    p0 = Counter(E.tolist()); tot = len(E); grupos = defaultdict(list)
    for d, e in zip(map(tuple, D), E.tolist()): grupos[d].append(e)
    nd = len(grupos); ne = len(p0); acept = {}
    for d, es in grupos.items():
        if len(es) < 1: continue
        b, k = Counter(es).most_common(1)[0]
        sc = sum(math.log2(((1 - rho) * (e == b) + rho * p0[e] / tot) / (p0[e] / tot)) for e in es) - math.log2(nd) - (b != 0) * math.log2(ne)
        if sc > umbral: acept[d] = (b, sc)
    censo.grupos = grupos
    return acept

def cierre(acept, K, d, pasos=3):
    "combina simetrias aceptadas (con signo) hasta 'pasos' sumandos; si dos caminos dan b distinto a la misma a, se queda la de mas puntos"
    G = {}
    for a, (b, sc) in acept.items(): G[a] = (b, sc); G[tuple(-v for v in a)] = (-b, sc)
    base = dict(G)
    for _ in range(pasos - 1):
        nuevo = dict(G)
        for (a1, (b1, s1)), (a2, (b2, s2)) in it.product(list(G.items()), list(base.items())):
            a = tuple(x + y for x, y in zip(a1, a2))
            if any(abs(v) >= K for v in a) or not any(a): continue
            s = min(s1, s2)
            if a not in nuevo or nuevo[a][1] < s: nuevo[a] = (b1 + b2, s)
        G = nuevo
    R = {}
    for a, (b, sc) in G.items():                                  # refutacion directa: si los datos tienen parejas con esa a, que digan esa b
        c, e = canon(a, b); es = censo.grupos.get(c, [])
        if not es or sum(x == e for x in es) >= .8 * len(es): R[a] = b
    return R

class Sim:
    "predice lo visto; si no, voto de las casillas vistas que una simetria aceptada trae hasta aqui; si no, el vecino"
    nombre = 'SIMETRIA'
    def __init__(s, X, Y, K, d, G=None):
        s.vis = dict(zip(map(tuple, X), Y)); s.K = K; s.d = d
        s.G = G if G is not None else cierre(censo(list(s.vis), list(s.vis.values())), K, d)
        s.vec = Vecino(X, Y, K, d)
    def __call__(s, x):
        x = tuple(x)
        if x in s.vis: return s.vis[x]
        v = Counter()
        for a, b in s.G.items():
            z = tuple(p - q for p, q in zip(x, a))
            if z in s.vis: v[s.vis[z] + b] += 1
        return v.most_common(1)[0][0] if v else s.vec(x)

class Tabla:
    nombre = 'TABLA'
    def __init__(s, X, Y, K, d): s.vis = dict(zip(map(tuple, X), Y)); s.m = Counter(Y).most_common(1)[0][0]
    def __call__(s, x): return s.vis.get(tuple(x), s.m)

class Vecino:
    nombre = 'VECINO'
    def __init__(s, X, Y, K, d): s.vis = dict(zip(map(tuple, X), Y)); s.P = np.array(list(s.vis)); s.V = np.array(list(s.vis.values()))
    def __call__(s, x):
        x = tuple(x)
        if x in s.vis: return s.vis[x]
        return int(s.V[np.abs(s.P - np.array(x)).sum(1).argmin()])

def mundo(tipo, K, d, rng, L=6):
    "f(x) = h[pi(x)] + c.x con pi(x) = P x mod q: simetrias = red {a : P a = 0 mod q}, con b = c.a"
    C = np.array(list(it.product(range(K), repeat=d)))
    if tipo == 'nada': f = rng.integers(0, L, len(C)); red = None
    else:
        P, q, c = dict(inv=([[1, 1, 0], [0, 0, 1]], [6, 6], [0, 0, 0]), equi=([[1, 1, 0], [0, 0, 1]], [6, 6], [1, 0, 0]),
                       grande=([[1, 1, 1]], [6], [0, 0, 0]), equig=([[1, 1, 1]], [6], [0, 1, 0]), excep=([[1, 1, 0], [0, 0, 1]], [6, 6], [0, 0, 0]))[tipo]
        P = np.array(P); q = np.array(q); c = np.array(c); cl = (C @ P.T) % q; idc = {t: i for i, t in enumerate(set(map(tuple, cl)))}
        h = rng.integers(0, L, len(idc)); f = np.array([h[idc[tuple(t)]] for t in cl]) + C @ c
        if tipo == 'excep': m = rng.random(len(C)) < .05; f[m] = rng.integers(0, L, m.sum())
        red = (P, q, c)
    return C, f, red

def oraculo_G(red, K, d):
    P, q, c = red; G = {}
    for a in it.product(range(-K + 1, K), repeat=d):
        a = np.array(a)
        if a.any() and not ((P @ a) % q).any(): G[tuple(a)] = int(c @ a)
    return G

def corre(semillas=12, K=6, d=3, Ns=(25, 50, 100, 150)):
    print(f'caja {K}^{d} = {K**d} casillas; acierto medio sobre TODAS las casillas; {semillas} semillas; consultas al azar con repeticion')
    for tipo in ['inv', 'equi', 'grande', 'equig', 'excep', 'nada']:
        for n in Ns:
            R = defaultdict(list)
            for sd in range(semillas):
                rng = np.random.default_rng([22, sd, n]); C, f, red = mundo(tipo, K, d, rng)
                k = rng.integers(0, len(C), n); X, Y = C[k], f[k].tolist()
                M = [Tabla(X, Y, K, d), Vecino(X, Y, K, d), Sim(X, Y, K, d)]
                if red is not None: M.append(Sim(X, Y, K, d, oraculo_G(red, K, d))); M[-1].nombre = 'ORACULO'
                for m in M: R[m.nombre].append(np.mean([m(x) == y for x, y in zip(C, f)]))
                R['n_sim'].append(len(M[2].G))
            print(f'{tipo:7s} n={n:4d} ' + ' '.join(f'{k}={np.mean(v):.3f}' for k, v in R.items()))

if __name__ == '__main__':
    corre(int(sys.argv[1]) if len(sys.argv) > 1 else 12)
