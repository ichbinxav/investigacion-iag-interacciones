"""61: saltos. Uso: 61_saltos.py libro | regla | mundo [semilla0 mundos ruido]"""
import sys, itertools, math
import numpy as np
from fractions import Fraction as Q
def libro():
    "T1 exhaustivo: leyes (bits b, perdida e) enteras; escalera contra argmin directo"
    tot = 0; casos = 0
    P = [(b, e) for b in range(5) for e in range(5)]
    for k in range(1, 5):
        for C in itertools.combinations(P, k):
            casos += 1
            cur = min(C, key=lambda c: (c[0], c[1])); b0 = cur[0]; n = Q(0); suma = Q(0); area = Q(0); einf = min(c[1] for c in C); tr = []
            while True:
                J = [(Q(c[0] - cur[0], cur[1] - c[1]), c[1], c) for c in C if c[1] < cur[1]]
                if not J: break
                t, _, c = min(J); area += (t - n) * (cur[1] - einf); suma += t * (cur[1] - c[1]); tr.append((t, cur, c)); n = t; cur = c
            ok = suma == area == cur[0] - b0
            # entre saltos la elegida es minima; bits suben, perdida baja
            T = [Q(0)] + [x[0] for x in tr] + [(tr[-1][0] if tr else Q(0)) + 7]; W = [min(C)] + [x[2] for x in tr]
            for i, w in enumerate(W):
                m = (T[i] + T[i + 1]) / 2; ok &= w[0] + m * w[1] == min(c[0] + m * c[1] for c in C)
            tot += not ok
    print('libro: conjuntos', casos, 'fallos', tot)
def regla():
    "T3: rival fijado de antemano. Error relativo de T'=n*b/S_n contra sqrt(v(1-f)/(f b))"
    r = np.random.default_rng(61); k = math.log(9)
    print('d b | v | f : dispersion robusta de ln(T\'/T), formula')
    for d in (.1, .5):
        for b in (10., 30., 100.):
            mu = d * .8 * k; v = (d * k * k - mu * mu) / mu; T0 = b / mu; N = int(T0 * 4) + 60; R = []
            X = np.where(r.random((3000, N)) < d, np.where(r.random((3000, N)) < .9, k, -k), 0.); S = X.cumsum(1)
            T = (S >= b).argmax(1) + 1; assert (S.max(1) >= b).mean() > .99
            s = f'{d} {b:.0f} | {v:.2f} |'
            for f in (.25, .5, .75):
                n = np.maximum(1, (f * T0)).astype(int); q = (T > n) & (S[:, n - 1] > 0); z = np.log(n * b / S[q, n - 1] / T[q])
                s += f'  {f}: {(np.percentile(z,84)-np.percentile(z,16))/2:.2f} vs {math.sqrt(v*(1-f)/(f*b)):.2f}'
            print(s)
def lenguaje():
    "todas las funciones de 4 bits con su formula mas corta (fichas en notacion prefija: 4 variables, no, y, o, xor)"
    V = [sum(1 << x for x in range(16) if x >> i & 1) for i in range(4)]; L = np.full(65536, 99); N = {1: np.array(V)}; L[V] = 1; t = 1
    while (L == 99).any() and t < 30:
        t += 1; A = [N[t - 1] ^ 65535] if t - 1 in N else []
        for i in range(1, (t - 1) // 2 + 1):
            a, b = N.get(i, []), N.get(t - 1 - i, [])
            if len(a) and len(b): A += [np.unique(o(a[:, None], b[None])) for o in (np.bitwise_and, np.bitwise_or, np.bitwise_xor)] if len(a) * len(b) < 4e7 else [np.unique(o(x, b)) for x in a for o in (np.bitwise_and, np.bitwise_or, np.bitwise_xor)]
        u = np.unique(np.concatenate(A)); u = u[L[u] == 99]; L[u] = t; N[t] = u
    return L
def mundo(s0, M, q):
    L = lenguaje(); print('fichas: funciones', dict(zip(*[a.tolist() for a in np.unique(L, return_counts=True)])))
    b = L * 3 * math.log(2); B = ((np.arange(65536)[:, None] >> np.arange(16)) & 1).astype(np.int8); k = math.log((1 - q) / q); m = -math.log(1 - q); H = 400
    malos = 0; ev = []; fr = []; pred = []; ns = []; falsos = 0; hechos = 0
    for w in range(M):
        r = np.random.default_rng([61, s0 + w]); g = int(r.choice(np.flatnonzero((L >= 5) & (L <= 9)))); E = np.zeros(65536); F = b.min(); tray = []; reg = []
        for n in range(1, H + 1):
            x = int(r.integers(16)); y = (g >> x & 1) ^ int(r.random() < q); E += k * (B[:, x] != y)   # perdida sin el suelo n*m, comun a todas
            S = b + E; glob = S.min()
            # regla del silencio: ampliar por longitud mientras quede una longitud < mejor marca
            while True:
                d = b <= F + 1e-9; best = S[d].min(); sig = b[b > F + 1e-9]
                if len(sig) and sig.min() < best - 1e-9: F = sig.min()
                else: break
            malos += best > glob + 1e-9; c = int(np.flatnonzero(S <= glob + 1e-9)[0]) if not tray or S[tray[-1]] > glob + 1e-9 else tray[-1]; tray.append(c)
            if n in (10, 25, 50, 100, 200):
                ev.append((n, int(d.sum())))
                G = E[c] - E; C = (b > b[c]) & (G > 1e-9) & d; T = n * (b - b[c]) / np.where(C, G, 1); T[~C] = 1e9
                lid = np.where(b > b[c], S, 1e9).argmin(); reg.append((n, T.min(), T[lid], c))
        tray = np.array(tray); J = np.flatnonzero(np.diff(tray)) + 2; ns.append(len(J)); hechos += tray[-1] == g
        for n, a, l, c in reg:
            j = J[J > n]; pred.append((n, a, l, j[0] if len(j) else 1e9, w))
    print('T2: momentos', M * H, 'optimo perdido', malos); ev = np.array(ev)
    for n in np.unique(ev[:, 0]): z = ev[ev[:, 0] == n, 1]; print(f'  n={n}: leyes miradas mediana {np.median(z):.0f}, p90 {np.percentile(z,90):.0f} de 65536')
    print('saltos por mundo (mediana)', np.median(ns), '| acaba en la ley cierta', hechos, 'de', M)
    P = np.array(pred, float); ent = P[:, 4] < M / 2
    print('prediccion del siguiente salto; Lindy = c*n con c ajustado en la 1a mitad de mundos; se mide en la 2a mitad')
    for n in (10, 25, 50, 100, 200):
        Z = P[(P[:, 0] == n)]; h = Z[:, 3] < 1e9; A = Z[h & (Z[:, 4] < M / 2)]; D = Z[h & (Z[:, 4] >= M / 2)]; no = Z[~h]
        if len(A) < 5 or len(D) < 5: print(f'  n={n}: solo {h.sum()} con salto'); continue
        e = lambda p, t: np.median(np.abs(np.log(np.minimum(p, H) / t))); c = np.median(A[:, 3])
        ca = np.median(np.log(A[:, 3] / np.minimum(A[:, 1], H))); cl = np.median(np.log(A[:, 3] / np.minimum(A[:, 2], H)))
        print(f'  n={n}: con salto {h.mean():.2f} | error |ln| minimo {e(D[:,1],D[:,3]):.2f}, corregido {np.median(np.abs(np.log(np.minimum(D[:,1],H)/D[:,3])+ca)):.2f}, lider {e(D[:,2],D[:,3]):.2f}, corregido {np.median(np.abs(np.log(np.minimum(D[:,2],H)/D[:,3])+cl)):.2f}, Lindy {e(np.full(len(D),c),D[:,3]):.2f}')
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'libro': libro()
    elif a[1] == 'regla': regla()
    else: mundo(int(a[2]), int(a[3]), float(a[4]))
