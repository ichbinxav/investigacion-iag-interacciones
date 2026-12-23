"""Consejo de testigos: certificado de acierto valido para todas las leyes a la vez, sin suponer que alguna sea cierta."""
import sys, math, time
import numpy as np
from scipy.special import betaln
from scipy.optimize import linprog
from scipy.stats import beta
G = 16; X = np.array([(a, b) for a in range(G) for b in range(G)]); N = len(X); A = 4
MIRA = [24, 40, 64, 100, 154, 235, 300]                  # las paradas de nucleo.py hasta 300
def banda(k, n, alfa):
    "intervalo para la probabilidad de acierto, valido a la vez en todo n (mezcla beta 1/2,1/2 + Ville; conocido)"
    if n == 0: return 0., 1.
    c = betaln(k + .5, n - k + .5) - betaln(.5, .5) + math.log(alfa)
    f = lambda p: c - (k * math.log(p) if k else 0) - ((n - k) * math.log(1 - p) if n - k else 0)
    def corta(a, b):                                      # f(a) > 0 (fuera), f(b) <= 0 (dentro)
        for _ in range(45):
            m = (a + b) / 2
            if f(m) > 0: a = m
            else: b = m
        return a                                          # se queda fuera: redondeo a favor de la prudencia
    e = 1e-12; h = min(max(k / n, e), 1 - e)
    return (corta(e, h) if f(e) > 0 else 0.), (corta(1 - e, h) if f(1 - e) > 0 else 1.)
def consejo(T, lo, hi, m, w):
    """menor acierto posible de m (vector de respuestas sobre las entradas, con pesos w) entre TODOS los mundos en
    los que cada testigo T[k] acierta entre lo[k] y hi[k]. Programa lineal: masa de cada respuesta en cada celda."""
    if not len(T): return 0.
    M = np.vstack([T, m]).T; C, inv = np.unique(M, axis=0, return_inverse=True); W = np.bincount(inv.ravel(), w)
    V = [(c, y) for c in range(len(C)) for y in set(C[c])]; n = len(V)
    H = np.array([[C[c][k] == y for c, y in V] for k in range(M.shape[1])], float)
    S = np.zeros((len(C), n)); S[[c for c, _ in V], range(n)] = 1
    r = linprog(H[-1], A_ub=np.vstack([S, -H[:-1], H[:-1]]), b_ub=np.concatenate([W, -np.array(lo), hi]), method='highs')
    return max(0., r.fun - 1e-7) if r.status == 0 else 0.
# ---------- lenguaje: 4096 leyes enteras cerradas y 4 formas de vecinos (ley nueva en cada parada)
LEY = np.array([((a * X[:, 0] + b * X[:, 1] + c) // s) % A for a in range(16) for b in range(16) for c in range(4) for s in (1, 2, 4, 8)], np.int8)
DD = np.abs(X[:, None] - X[None]).sum(2) + 1e-3 * np.abs(X[:, None] - X[None]).max(2)
def vecinos(i, y, k):
    "respuesta en todo el dominio y acierto dejando uno fuera"
    d = DD[:, i]; o = np.argsort(d, 1, kind='stable')[:, :k]
    v = np.stack([(y[o] == q).sum(1) for q in range(A)], 1).argmax(1)
    e = DD[np.ix_(i, i)].copy(); np.fill_diagonal(e, 99); o = np.argsort(e, 1, kind='stable')[:, :k]
    return v.astype(np.int8), (np.stack([(y[o] == q).sum(1) for q in range(A)], 1).argmax(1) == y).mean()
def inventa(i, y):
    "prueba las 4100 leyes con los datos que le den y devuelve la que mejor parece"
    n = len(i); h = (LEY[:, i] == y).mean(1); j = int(h.argmax()); R = [(h[j] - math.sqrt(math.log(len(LEY)) / 2 / n), LEY[j], h[j])]
    for k in (1, 3, 5, 9):
        v, a = vecinos(i, y, k); R.append((a, v, a))
    return max(R, key=lambda r: r[0])
def mundo(t, r):
    "devuelve P[entrada, respuesta]"
    if t == 'azar': return np.full((N, A), 1 / A)
    if t == 'azar_sesgado': return np.tile([.85, .05, .05, .05], (N, 1))
    if t == 'ley': f, e = LEY[r.integers(len(LEY))], .03
    else:                                                 # regiones de Voronoi: ninguna ley del lenguaje es cierta
        c = r.uniform(0, G, (5, 2)); f = ((X[:, None] - c[None]) ** 2).sum(2).argmin(1) % A; e = {'regiones': 0., 'regiones_ruido': .05}[t]
    P = np.full((N, A), e / (A - 1)); P[range(N), f] = 1 - e; return P
MET = ['ingenua', 'apartar 1/3', 'bonferroni', 'testigo solo', 'herencia', 'consejo', 'ultima heredada']
def vida(t, r, alfa=.05):
    P = mundo(t, r); w = np.full(N, 1 / N); I = r.integers(0, N, 300); Y = (P[I].cumsum(1) < r.random(300)[:, None]).sum(1); ac = lambda m: float(P[range(N), m].mean())
    T = []; nac = []; sal = {m: [] for m in MET}; roto_todas = False
    for q, n in enumerate(MIRA):
        i, y = I[:n], Y[:n]; _, m, a = inventa(i, y); par = alfa / len(MIRA); cp = lambda k, n, a: 0. if k == 0 else float(beta.ppf(a, k, n - k + 1))
        sal['ingenua'].append((cp(int((m[i] == y).sum()), n, alfa), ac(m)))
        z = np.arange(n) % 3 == 2; _, mh, _ = inventa(i[~z], y[~z]); sal['apartar 1/3'].append((cp(int((mh[i[z]] == y[z]).sum()), int(z.sum()), par), ac(mh)))
        h = (LEY[:, i] == y).sum(1); j = int(h.argmax()); sal['bonferroni'].append((cp(int(h[j]), n, par / len(LEY)), ac(LEY[j])))
        B = [banda(int((T[k][I[nac[k]:n]] == Y[nac[k]:n]).sum()), n - nac[k], alfa / ((k + 1) * (k + 2))) for k in range(len(T))]
        if not T: [sal[x].append((0., ac(m))) for x in MET[3:]]
        else:
            lo, hi = map(list, zip(*B)); k = int(np.argmax(lo)); sal['testigo solo'].append((lo[k], ac(T[k])))
            her = max(l - float((x != m).mean()) for l, x in zip(lo, T)); sal['herencia'].append(max((max(0., her), ac(m)), (lo[k], ac(T[k])), key=lambda c: c[0]))
            sal['ultima heredada'].append((max(0., her), ac(m)))
            voto = np.stack([sum(l * (x == v) for l, x in zip(lo, T)) for v in range(A)], 1).argmax(1); R = []
            for c in (m, voto, T[k]): R.append((consejo(np.array(T), lo, hi, c, w), ac(c)))
            sal['consejo'].append(max(R, key=lambda c: c[0]))
            D = np.array([(LEY != x).mean(1) for x in T]); L = (np.array(lo)[:, None] - D).max(0); roto_todas |= bool((L > P[range(N), LEY].mean(1) + 1e-9).any())
        T.append(m); nac.append(n)
    return sal, roto_todas
if __name__ == '__main__':
    t, s0, s1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = []; t0 = time.time()
    for s in range(s0, s1):
        if time.time() - t0 > 50: break
        R.append(vida(t, np.random.default_rng([17, s, len(t)])))
    print(t, 'vidas', len(R), 'segundos', round(time.time() - t0), '| rota la herencia en alguna de las 4096 leyes:', sum(b for _, b in R))
    for m in MET:
        S = np.array([r[0][m] for r in R]); f = S[:, :, 0] >= .8; prim = [MIRA[int(x.argmax())] if x.any() else 999 for x in f]
        print(f"  {m:13s} promesa rota {np.mean((S[:, :, 0] > S[:, :, 1] + 1e-9).any(1)):.3f} | con 300: certifica {S[:, -1, 0].mean():.3f} acierta {S[:, -1, 1].mean():.3f} | se fia(80%) {f[:, -1].mean():.3f}, mal fiada {np.mean((f & (S[:, :, 1] < .8)).any(1)):.3f} | con 154: certifica {S[:, 4, 0].mean():.3f}")
