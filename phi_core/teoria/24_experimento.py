"""24. Componer lo visto por separado: certificado del zigzag frente a la mejor ley corta. Mundos inventados aqui."""
import itertools as it, math, sys, time
import numpy as np
M, V, Q = 8, 3, 3
SETS = {k: [np.array(R, int) for R in it.combinations(range(M), k)] for k in range(4)}
def cod(X, R):
    c = np.zeros(len(X), int)
    for j in R: c = c * V + X[:, j]
    return c
def cuentas(X, y, R):
    n = np.zeros((V ** len(R), Q)); np.add.at(n, (cod(X, R), y), 1); return n
def certifica(X, y, T, k):
    "valor si todas las leyes de <= k lectores que encajan coinciden; -1 si no"
    val = np.full(len(T), -2)
    for R in SETS[k]:
        n = cuentas(X, y, R)
        if (n > 0).sum(1).max() > 1: continue
        p = np.where(n.sum(1) > 0, n.argmax(1), -1)[cod(T, R)]; val = np.where(val == -2, p, np.where(val == p, val, -1))
    return np.where(val == -2, -1, val)
def mezcla(X, y, T, k, ruido, solo_mejor=False):
    "media bayesiana sobre lectores (o solo el mejor): probabilidad de cada salida, y si la celda se ha visto"
    L, P, H = [], [], []; a, b = math.log(1 - ruido), math.log(ruido / (Q - 1))
    for r in range(k + 1):
        for R in SETS[r]:
            n = cuentas(X, y, R); s = n.sum(1, keepdims=True); l = n * a + (s - n) * b; m = l.max(1, keepdims=True); w = np.exp(l - m); z = w.sum(1, keepdims=True)
            L.append(float((m[:, 0] + np.log(z[:, 0] / Q)).sum()) - math.log(len(SETS[r]))); w /= z; c = cod(T, R); P.append((w * (1 - ruido - ruido / (Q - 1)) + ruido / (Q - 1))[c]); H.append(s[c, 0] > 0)
    L = np.array(L)
    if solo_mejor: i = int(L.argmax()); return P[i], H[i]
    w = np.exp(L - L.max()); w /= w.sum(); return np.tensordot(w, np.array(P), 1), None
def mundo(g, r):
    R = g.choice(M, r, replace=False)
    while True:                                   # tabla que de verdad lee los r mandos
        t = g.integers(0, Q, (V,) * r)
        if all((t != np.take(t, [0], axis=i)).any() for i in range(r)): break
    return lambda X: t[tuple(X[:, j] for j in R)]
def datos(g, caso):
    A = g.integers(0, V, (30, M)); A[:, 4:] = 0; B = g.integers(0, V, (30, M)); B[:, :4] = 0; J = g.integers(0, V, (20, M))
    return dict(solas=np.vstack([A, B]), mixto=np.vstack([A, B, J]), azar=g.integers(0, V, (80, M)))[caso]
def tabla(ruido, n=150):
    print(f'\nruido {ruido}. Cada casilla: contesta% / falla% de lo que contesta. k supuesto = 2', flush=True)
    print('datos  lectores | certificado   | corta siempre | corta, celda vista | mezcla >=.95')
    for caso in ('solas', 'mixto', 'azar'):
        for r in (1, 2, 3):
            z = np.zeros((4, 2)); tot = 0
            for i in range(n):
                g = np.random.default_rng([24, r, i, int(ruido * 100)]); f = mundo(g, r); X = datos(g, caso); y = f(X); q = g.random(len(y)) < ruido; y = np.where(q, (y + g.integers(1, Q, len(y))) % Q, y)
                T = g.integers(0, V, (60, M)); T = T[(T[:, :4] > 0).any(1) & (T[:, 4:] > 0).any(1)]; v = f(T); tot += len(T); e = max(ruido, .001)
                c = certifica(X, y, T, 2); p, h = mezcla(X, y, T, 2, e, True); b, _ = mezcla(X, y, T, 2, e); u = p.argmax(1); w = b.argmax(1); s = b.max(1) >= .95 * (1 - ruido)
                for j, (ok, x) in enumerate(((c >= 0, c), (np.ones(len(T), bool), u), (h, u), (s, w))): z[j] += ok.sum(), (ok & (x != v)).sum()
            print(f'{caso:6} {r}       | ' + ' | '.join(f'{100*a/tot:5.1f} /{100*b/max(a,1):5.1f}' for a, b in z), flush=True)
def elegir(n=40, tope=150):
    """observaciones hasta que el certificado decide el 95% de los compuestos y hasta que la ley mas corta acierta el 99%, segun como se elija.
    discrepancia: votan solo las leyes con la celda vista. relleno: cada ley contesta siempre (hueco = lo mas frecuente), como hacen las leyes concretas del nucleo.
    pares: no mira salidas, prefiere pares de valores no vistos. huecos: discrepancia + leyes vivas con la celda vacia"""
    print('\nobservaciones extra tras A sola + B sola (60): certificar el 95% (media, peor) | corta acierta el 99% (media, peor) | pasos con discrepancia > 0')
    for r in (1, 2):
        for modo in ('azar', 'discrepancia', 'relleno', 'pares', 'huecos'):
            o, o2, hay, pasos = [], [], 0, 0
            for i in range(n):
                g = np.random.default_rng([25, r, i]); f = mundo(g, r); X = datos(g, 'solas'); y = f(X); T = g.integers(0, V, (100, M)); vt = f(T); k = 0; a = b = None
                while k <= tope:
                    if a is None and (certifica(X, y, T, 2) >= 0).mean() >= .95: a = k
                    if b is None and (mezcla(X, y, T, 2, .001, True)[0].argmax(1) == vt).mean() >= .99: b = k
                    if a is not None and b is not None: break
                    D = g.integers(0, V, (40, M)); S = np.zeros((40, Q + 1)); W = np.zeros(40); may = np.bincount(y, minlength=Q).argmax()
                    for R in SETS[2]:
                        c = cuentas(X, y, R); vis = c.sum(1) > 0; q = cod(D, R); W += ~vis[q]
                        if (c > 0).sum(1).max() < 2: S[np.arange(40), np.where(vis, c.argmax(1), may if modo == 'relleno' else Q)[q]] += 1
                    d = S[:, :Q].sum(1) - S[:, :Q].max(1); hay += d.max() > 0; pasos += 1
                    s = 0 if modo == 'azar' else int((W if modo == 'pares' else d + S[:, Q] if modo == 'huecos' else d).argmax())
                    X = np.vstack([X, D[s]]); y = f(X); k += 1
                o.append(tope if a is None else a); o2.append(tope if b is None else b)
            print(f'lectores {r} {modo:13} | {np.mean(o):5.1f} {max(o):4} | {np.mean(o2):5.1f} {max(o2):4} | {hay}/{pasos}', flush=True)
def azar_cose(n=40):
    "fraccion de disenos al azar que cosen TODO (para cualquier mundo), k=2, m=8, frente a la fuerza 4"
    print('\ndisenos al azar, m=8 v=3 k=2: % que lo decide todo; cota 2v^k-1=17; fuerza 4 necesita >=81; cota demostrada N para fallo<=.05:', math.ceil(2 * 9 * math.log(4 * 9 * 28 ** 2 / .05)))
    S = SETS[2]; cu = SETS[2]
    def cose(X):
        C = [cod(X, R) for R in S]
        if any(len(np.unique(c)) < 9 for c in C): return False
        for a in range(len(S)):
            for b in range(a + 1, len(S)):
                p = list(range(18))
                def ra(i):
                    while p[i] != i: i = p[i]
                    return i
                for i, j in set(zip(C[a].tolist(), C[b].tolist())): p[ra(i)] = ra(9 + j)
                if len({ra(i) for i in range(18)}) != V ** len(set(S[a]) & set(S[b])): return False
        return True
    f4 = [R for R in it.combinations(range(M), 4)]
    for N in (40, 60, 80, 100, 130, 200, 400, 800):
        z = [0, 0]
        for i in range(n):
            X = np.random.default_rng([26, N, i]).integers(0, V, (N, M)); z[0] += cose(X); z[1] += all(len(np.unique(cod(X, R))) == 81 for R in f4)
        print(f'N={N}: zigzag {100*z[0]/n:.0f}%   fuerza 4 {100*z[1]/n:.0f}%', flush=True)
if __name__ == '__main__':
    t = time.process_time(); {'0': lambda: tabla(0.), '5': lambda: tabla(.05), 'e': elegir, 'z': azar_cose}[sys.argv[1]](); print('segundos', round(time.process_time() - t, 1))
