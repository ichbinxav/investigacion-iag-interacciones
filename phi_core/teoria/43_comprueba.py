"""Comprueba los teoremas de 43.md. Uso: 43_comprueba.py"""
import itertools, math, numpy as np
from fractions import Fraction as F
r = np.random.default_rng(43)
V = lambda N, m: F(N*N - N*(m-1)) + F(m*(m-1), 2)
def reparto(p, m, R):
    "T1: probabilidad de que cada idea entre en una llamada (m huecos, R llamadas): llenar por niveles"
    p = np.asarray(p, float)
    if R == 1 or (p > 0).sum() <= m: e = np.zeros(len(p)); e[np.argsort(-p, kind='stable')[:m]] = 1; return e
    a, b = 0., p.max()                                   # nivel L: p(1-e)^(R-1) = L
    for _ in range(200):
        L = (a+b)/2; e = np.where(p > L, 1-(L/np.maximum(p, 1e-300))**(1/(R-1)), 0.)
        if e.sum() > m: a = L
        else: b = L
    return e
def sortea(e, m, r):
    "m ideas distintas, cada una con probabilidad e (muestreo sistematico, conocido)"
    q = r.permutation(len(e)); c = np.cumsum(e[q]); c *= m/c[-1]; return q[np.minimum(np.searchsorted(c, r.random()+np.arange(m), side='right'), len(e)-1)]
if __name__ == '__main__':
    # T1. frente a mezclas en rejilla, todas; y toda regla fija es peor si R>=2
    n = mal = fija = 0
    for N in (3, 4):
        for p in itertools.product(range(1, 5), repeat=N):
            if list(p) != sorted(p, reverse=True): continue
            P = np.array(p)/sum(p)
            for m in range(1, N):
                G = np.array([g for g in itertools.product(range(9), repeat=N) if sum(g) == 8*m])/8
                for R in (1, 2, 3, 5):
                    e = reparto(P, m, R); val = P@(1-(1-e)**R); n += 1; mal += (abs(e.sum()-m) > 1e-9) + ((1-(1-G)**R)@P > val+1e-9).any(); fija += (R > 1) and not val > P[:m].sum()+1e-9
    print('T1 casos', n, 'peor que la rejilla', mal, 'fija no superada con R>=2', fija)
    e = reparto(np.array([4, 3, 2, 1, 1])/11, 2, 3); c = np.zeros(5); dup = 0
    for _ in range(20000): s = sortea(e, 2, r); c[s] += 1; dup += len(set(s)) < 2
    print('sorteo: error max de frecuencia %.4f, repetidos %d' % (abs(c/20000-e).max(), dup))
    # T2. relojes: todos los de rejilla, exactos. prologo k + ciclo m
    for N, S, g in ((2, 2, 4), (3, 2, 4), (3, 3, 2), (4, 2, 3), (4, 3, 2), (4, 4, 1), (5, 3, 1)):
        Q = [tuple(F(a, g) for a in x) for x in itertools.product(range(g+1), repeat=N) if sum(x) == g]; n = mal = 0; mn = None
        for qs in itertools.product(Q, repeat=S):
            for k in range(S):
                T = F(0)
                for c in range(N):
                    v = F(1); A = F(0)
                    for j in range(k): A += v; v *= 1-qs[j][c]
                    w = F(1); L = F(0)
                    for j in range(k, S): L += w; w *= 1-qs[j][c]
                    if v == 0: T += A
                    elif w == 1: T = None; break
                    else: T += A + v*L/(1-w)
                if T is None: continue
                n += 1; mal += T < V(N, S); mn = T if mn is None or T < mn else mn
        print('T2 N=%d S=%d rejilla 1/%d: %d relojes finitos, %d fallos, minimo %s, cota %s' % (N, S, g, n, mal, mn, V(N, S)))
    # T3. maquinas generales al azar: N - D
    mal = conj = 0; hol = 9.
    for _ in range(4000):
        N, S = int(r.integers(2, 7)), int(r.integers(1, 5)); K = r.dirichlet(np.full(N*S, r.choice([.02, .1, 1.])), S).reshape(S, N, S); K = (K+1e-9)/(1+1e-9*N*S); M = K.sum(1); I = np.eye(S)
        T = np.mean([np.linalg.solve(I-M+K[:, c], np.ones(S))[0] for c in range(N)]); D = np.linalg.solve(I[1:, 1:]-M[1:, 1:], np.ones(S-1)).max() if S > 1 else 0.
        mal += T < N-D-1e-6; hol = min(hol, T-N+D); conj += S <= N and T < float(V(N, S))/N-1e-6
    print('T3 4000 maquinas generales: fallos', mal, 'holgura minima %.4f' % hol, '| conjetura rota', conj)
    # curva: 1000 ideas, 20 por llamada
    N, m = 1000, 20
    for R in (1, 2, 5, 20, 50, 200): print('llamadas %3d  fija %.3f  dado %.3f  apuntando fallos %.3f' % (R, m/N, 1-(1-m/N)**R, min(1, R*m/N)))
    p = 1/np.arange(1, N+1); p /= p.sum()
    for R in (1, 2, 5, 20, 50): e = reparto(p, m, R); print('creencia 1/rango, llamadas %2d: fija %.3f  dado uniforme %.3f  dado T1 %.3f  ideas seguras %d' % (R, p[:m].sum(), 1-(1-m/N)**R, p@(1-(1-e)**R), (e > .99).sum()))
