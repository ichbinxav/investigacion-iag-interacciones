"""58: NAE (puerta que NO es de interaccion pura y tiene kappa 2); rho no reconoce profundidad; la sonda del enchufe se queda sin mandos; Gauss resuelve la suma mod 3 profunda."""
import itertools, random, numpy as np
from collections import Counter
def kappa(f, n):
    X = list(itertools.product((0, 1), repeat=n)); tot = Counter(map(f, X))
    for k in range(1, n + 1):
        for T in itertools.combinations(range(n), k):
            for v in itertools.product((0, 1), repeat=k):
                c = Counter(f(x) for x in X if all(x[i] == w for i, w in zip(T, v)))
                if any(c[y] * 2**k != tot[y] for y in tot): return k
    return 99
def rho(f, n):
    X = list(itertools.product((0, 1), repeat=n)); c = Counter(map(f, X)); N = len(X); var = 1 - sum((v / N)**2 for v in c.values())
    return sum(sum(f(x) != f(x[:i] + (1 - x[i],) + x[i+1:]) for x in X) / N / 2 for i in range(n)) / var
nae = lambda x: int(len(set(x)) > 1); par = lambda x: sum(x) % 2; may = lambda x: int(2 * sum(x) > len(x))
for nom, f, n in (('NAE3', nae, 3), ('NAE4', nae, 4), ('paridad3', par, 3), ('mayoria9', may, 9), ('mayoria5', may, 5)): print(nom, 'kappa', kappa(f, n), 'rho %.2f' % rho(f, n), 'hojas', n)
r = random.Random(0); al = [tuple(r.getrandbits(1) for _ in range(256)) for _ in range(5)]
for t in al: g = lambda x: t[int(''.join(map(str, x)), 2)]; print('tabla al azar de 8: kappa', kappa(g, 8), 'rho %.2f' % rho(g, 8))
def sonda(f, n, a, rondas=20):
    D0 = Di = 0; D = np.zeros(n)
    for _ in range(rondas):
        u = [r.randrange(a) for _ in range(n)]; y = f(u); Di += y != f([r.randrange(a) for _ in range(n)])
        for i in range(n): v = list(u); v[i] = r.randrange(a); D[i] += f(v) != y
    D /= rondas; m = np.median(D); return [i for i in range(n) if D[i] > m + 3 * np.sqrt(max(m * (1 - m), .02) / rondas)]
for n, k in ((2, 2), (4, 3), (4, 4), (6, 4), (12, 4)): print('sonda sin ruido, suma mod 3 de', k, 'de', n, '| recupera todos los mandos en', sum(sonda(lambda x: sum(x[:k]) % 3, n, 3) == list(range(k)) for _ in range(200)), 'de 200')
def gauss(X, Y, p=3):
    M = np.c_[X, np.ones(len(X), int), Y] % p; fila = 0; piv = []
    for c in range(M.shape[1] - 1):
        j = next((j for j in range(fila, len(M)) if M[j, c]), None)
        if j is None: return None
        M[[fila, j]] = M[[j, fila]]; M[fila] = M[fila] * pow(int(M[fila, c]), -1, p) % p
        for j in range(len(M)):
            if j != fila: M[j] = (M[j] - M[j, c] * M[fila]) % p
        fila += 1
    return M[:fila, -1]
g = np.random.default_rng(0)
for n in (16, 28):
    for ruido in (0, .1):
        ok = 0; it = 0
        for _ in range(6):
            w = np.zeros(n, int); w[g.choice(n, 4, False)] = 1; X = g.integers(0, 3, (200, n)); Y = X @ w % 3; z = g.random(200) < ruido; Y = np.where(z, g.integers(0, 3, 200), Y)
            for q in range(3000):
                it += 1; s = g.choice(200, n + 6, False) if ruido else np.arange(n + 12); h = gauss(X[s], Y[s])
                if h is not None and ((X @ h[:-1] + h[-1]) % 3 == Y).mean() > .7: ok += (h[:-1] == w).all(); break
                if q > 150: break
        print('eliminacion pasiva n', n, 'ruido', ruido, 'aciertos', ok, '/6 intentos medios', it / 6)
