"""Sumar evidencia de tablas 3x3 (3 simbolos) vistas a trozos, con nombres nuevos en cada universo.
Uso: 05_memoria.py casillas_por_universo piezas_en_la_biblioteca ruido [K]"""
import sys, itertools, math, time
import numpy as np
r, B, ruido = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); K = int(sys.argv[4]) if len(sys.argv) > 4 else 60; NS = 14
n = m = 3; N = 9; POT = 3 ** np.arange(N)
TAB = (np.arange(3 ** N)[:, None] // POT) % 3
CEL = np.array([[p[i] * 3 + q[j] for i in range(3) for j in range(3)] for p in itertools.permutations(range(3)) for q in itertools.permutations(range(3))]); SAL = np.array(list(itertools.permutations(range(3))))
GC = np.repeat(np.arange(36), 6); GS = np.tile(np.arange(6), 36)
canon = np.full(3 ** N, 3 ** N)
for c in CEL:
    for s in SAL: canon = np.minimum(canon, s[TAB[:, c]] @ POT)
REP, ORB = np.unique(canon, return_inverse=True); TAM = np.bincount(ORB); nO = len(REP)
hit, miss = math.log(1 - ruido + ruido / 3), math.log(max(ruido, 1e-9) / 3)
def lik(cs, vs): return np.where(TAB[:, cs] == vs, hit, miss).sum(1)      # log p(datos | tabla)
def orb(L):                                                              # log p(datos | pieza) = media sobre nombres
    M = L.max(); return np.log(np.bincount(ORB, np.exp(L - M), nO) / TAM + 1e-300) + M
def predice(cs, vs, q, w):                                               # w = peso de cada pieza
    p = np.exp(lik(cs, vs)) * (w / TAM)[ORB]; return np.array([p[TAB[:, q] == v].sum() for v in range(3)]) / p.sum()
def mundo(rg, T, k):
    g = rg.integers(216); X = SAL[GS[g]][TAB[T][CEL[GC[g]]]]; cs = rg.permutation(N)[:k]; vs = X[cs].copy(); e = rg.random(k) < ruido; vs[e] = rg.integers(0, 3, e.sum()); return X, cs, vs
def em(L, vueltas=60, eps=.05):                                          # suma aditiva de evidencia, varias vueltas
    P = np.exp(L - L.max(1, keepdims=True)); w = np.ones(nO) / nO
    for _ in range(vueltas): z = P * w; w = (1 - eps) * (z / z.sum(1, keepdims=True)).mean(0) + eps / nO
    return w
def pega(U, umbral):                                                     # rival: pegar cada tabla al mejor prototipo si coincide bastante
    A = []
    for cs, vs in U:
        m_ = (-9, None, None)
        for k, C in enumerate(A):
            lp = np.log((C + .3) / (C.sum(1, keepdims=True) + .9)); s = lp[CEL[GC][:, cs], SAL[GS][:, vs]].sum(1) + len(cs) * math.log(3); g = int(s.argmax())
            if s[g] > m_[0]: m_ = (s[g], k, g)
        if m_[1] is None or m_[0] < umbral: A.append(np.zeros((9, 3))); k, g = len(A) - 1, 0
        else: k, g = m_[1:]
        np.add.at(A[k], (CEL[GC[g], cs], SAL[GS[g], vs]), 1.)
    return A
def pred_pega(A, cs, vs, q):                                             # el rival mezcla prototipos y nombres con su verosimilitud (version fuerte)
    p = np.full(3, 1e-9)
    for C in A:
        lp = np.log((C + .3) / (C.sum(1, keepdims=True) + .9)); s = np.exp(lp[CEL[GC][:, cs], SAL[GS][:, vs]].sum(1)) * C.sum()
        for v in range(3): p[v] += (s * np.exp(lp[CEL[GC, q], SAL[GS, v]])).sum()
    return p / p.sum()
def protos(U, B, rg, vueltas=25, reinicios=4):                              # rival mas fuerte: mezcla de B prototipos ajustada en varias vueltas, sabiendo B
    I = np.array([CEL[GC][:, cs] for cs, _ in U]); V = np.array([SAL[GS][:, vs] for _, vs in U]); m_ = (-1e9, None)
    for _ in range(reinicios):
        A = rg.dirichlet([1.] * 3, (B, 9)) * 3
        for _ in range(vueltas):
            lp = np.log((A + .1) / (A.sum(2, keepdims=True) + .3)); s = lp[:, I, V].sum(3) + np.log((A.sum((1, 2)) + 1) / (A.sum() + B))[:, None, None]; M = s.max((0, 2)); q = np.exp(s - M[None, :, None]); Z = q.sum((0, 2)); q /= Z[None, :, None]; A = np.zeros((B, 9, 3))
            for b in range(B): np.add.at(A[b], (I, V), q[b][:, :, None])
        v = (np.log(Z) + M).sum()
        if v > m_[0]: m_ = (v, A)
    return list(m_[1])
def moda(cs, vs, q):                                                     # sin memoria: fila y columna
    c = np.full(3, .3)
    for a, v in zip(cs, vs): c[v] += (a // 3 == q // 3) + (a % 3 == q % 3) + .2
    return c / c.sum()
if __name__ == '__main__':
    t0 = time.time(); res = {k: [] for k in ('moda', 'todas iguales', 'pegar', 'prototipos EM', 'suma (1 vuelta)', 'suma (EM)', 'saber la biblioteca')}; t = 5
    for sem in range(NS):
        rg = np.random.default_rng([5, sem]); bib = rg.choice(nO, B, replace=False, p=TAM / TAM.sum()); U = [mundo(rg, REP[rg.choice(bib)], r)[1:] for _ in range(K)]
        L = np.array([orb(lik(*u)) for u in U]); u0 = np.ones(nO) / nO; w1 = u0 * 1.
        for l in L: z = np.exp(l - l.max()) * w1; w1 = w1 + z / z.sum()
        w1 = .95 * w1 / w1.sum() + .05 / nO; wE = em(L); wO = np.zeros(nO); wO[bib] = 1 / B; H = protos(U, B, rg); A = min((pega(U, h) for h in (1., 2., 3.)), key=len) if r < 4 else pega(U, 2.)
        loc = {k: [] for k in res}
        for _ in range(25):
            X, cs, vs = mundo(rg, REP[rg.choice(bib)], t)
            for q in set(range(9)) - set(cs):
                for k, p in (('moda', moda(cs, vs, q)), ('todas iguales', predice(cs, vs, q, u0)), ('pegar', pred_pega(A, cs, vs, q)), ('prototipos EM', pred_pega(H, cs, vs, q)), ('suma (1 vuelta)', predice(cs, vs, q, w1)), ('suma (EM)', predice(cs, vs, q, wE)), ('saber la biblioteca', predice(cs, vs, q, wO))): loc[k].append((p.argmax() == X[q], -math.log2(max(p[X[q]], 1e-9))))
        for k in res: res[k].append(np.mean(loc[k], 0))
    print(f'r={r} piezas={B} ruido={ruido} K={K} t={t} seg={time.time()-t0:.0f}'); E = np.array(res['suma (EM)'])
    for k, v in res.items(): v = np.array(v); d = E[:, 0] - v[:, 0]; print(f'  {k:22s} acierto {v[:,0].mean():.3f}  bits {v[:,1].mean():.3f}   EM menos este {d.mean():+.3f} +- {d.std()/NS**.5:.3f}')
