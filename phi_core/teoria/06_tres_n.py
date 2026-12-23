"""Teorema 3(n-1): cualquier grupo ABELIANO disfrazado se lee entero con exactamente 3(n-1) celdas elegidas, sin saber que grupo es."""
import importlib.util, os, sys, itertools, math
import numpy as np
sp = importlib.util.spec_from_file_location('d6', os.path.join(os.path.dirname(os.path.abspath(__file__)), '06_disfraz.py')); d = importlib.util.module_from_spec(sp); sp.loader.exec_module(d)
def telescopio(f, n, ventaja=1, repaso=0, r=None):
    "devuelve la tabla, o None si se contradice o falla el repaso de celdas al azar"
    memo = {}
    def lee(x, y):
        if (x, y) not in memo:
            c = {}
            while True:
                z = f(x, y); c[z] = c.get(z, 0) + 1; v = sorted(c.values())[-2:]
                if v[-1] - (v[0] if len(v) > 1 else 0) >= ventaja: break
            memo[x, y] = max(c, key=c.get)
        return memo[x, y]
    f0 = [lee(0, y) for y in range(n - 1)]; falta = set(range(n)) - set(f0)
    if len(falta) != 1: return None
    f0 = np.array(f0 + [falta.pop()]); inv = np.argsort(f0); H = np.arange(n)[None]; T = np.zeros((n, n), int); T[0] = f0      # H: permutaciones de columnas ya conocidas (un subgrupo)
    for x in range(1, n):
        s = inv[lee(x, 0)]; k = np.flatnonzero(H[:, 0] == s)
        if len(k): T[x] = f0[H[k[0]]]; continue
        w = -np.ones(n, int); w[H[:, 0]] = H[:, s]; y = s; m = 1; O = set(H[:, 0].tolist())
        while y not in O:                                   # primer ciclo: da el orden relativo m y el elemento h* = g^m
            if w[y] >= 0: return None
            v = inv[lee(x, y)]; w[H[:, y]] = H[:, v]; y = v; m += 1
        m -= 0; h = H[np.flatnonzero(H[:, 0] == y)[0]]
        for c in range(n):                                  # los demas ciclos: m-1 lecturas y el cierre sale gratis
            if w[c] >= 0: continue
            y = c
            for _ in range(m - 1):
                if w[y] >= 0: return None
                v = inv[lee(x, y)]; w[H[:, y]] = H[:, v]; y = v
            if w[y] >= 0: return None
            w[H[:, y]] = H[:, h[c]]
        if len(set(w.tolist())) < n or (w < 0).any(): return None
        T[x] = f0[w]; P = [H]
        for _ in range(m - 1): P.append(w[P[-1]])
        H = np.concatenate(P)
        if len(H) > n: return None
    for _ in range(repaso):
        x, y = r.integers(n, size=2)
        if lee(int(x), int(y)) != T[x, y]: return None
    return T
def abelianos(n):
    "todos los grupos abelianos de orden n, como listas de factores potencia de primo"
    def par(k, t):
        if k == 0: yield (); return
        for i in range(min(k, t), 0, -1):
            for q in par(k - i, i): yield (i,) + q
    f = []; m = n; p = 2
    while m > 1:
        e = 0
        while m % p == 0: m //= p; e += 1
        if e: f.append([tuple(p ** i for i in q) for q in par(e, e)])
        p += 1
    return ['Z' + 'x'.join(str(a) for q in c for a in q) for c in itertools.product(*f)]
if __name__ == '__main__':
    for g in ('Z2', 'Z3', 'Z4', 'Z2x2'):
        G = d.grupo(g); n = len(G); P = [np.array(p) for p in itertools.permutations(range(n))]; tot = mal = 0; Q = set()
        for a in P:
            for b in P:
                for c in P:
                    F = c[G[a][:, b]]; f = d.Mundo(F, 0, np.random.default_rng(0)) if tot % 1 else None; v = set(); T = telescopio(lambda x, y: (v.add((int(x), int(y))), int(F[x, y]))[1], n); tot += 1; Q.add(len(v)); mal += T is None or not (T == F).all()
        print(g, 'TODOS los disfraces', tot, 'fallos', mal, 'celdas', Q, '3(n-1)=', 3 * (n - 1), flush=True)
    r = np.random.default_rng(1); tot = mal = 0; dist = 0; ng = 0
    for n in range(2, 65):
        for g in abelianos(n):
            G = d.grupo(g); ng += 1
            for _ in range(5):
                F = d.disfraza(G, r); v = set(); T = telescopio(lambda x, y: (v.add((int(x), int(y))), int(F[x, y]))[1], n); tot += 1; mal += T is None or not (T == F).all(); dist += len(v) != 3 * (n - 1)
    print('grupos abelianos de orden 2..64:', ng, 'disfraces', tot, 'fallos', mal, 'con numero de celdas distinto de 3(n-1):', dist, flush=True)
    print('mundos que NO son abelianos: tabla mala aceptada sin repaso / con repaso de 8 celdas, de 100')
    for g in ('D16', 'S4', 'A5', 'latino'):
        a = b = 0
        for _ in range(100):
            if g == 'latino':
                n = 16; F = d.disfraza(d.grupo('Z16'), r)
                for _ in range(200):                        # cuadrado latino embarullado con cambios de ciclos entre filas
                    i, j = r.choice(n, 2, False); s = int(r.integers(n)); cy = [s]
                    while True:
                        y = int(np.flatnonzero(F[i] == F[j][cy[-1]])[0])
                        if y == s: break
                        cy.append(y)
                    F[i, cy], F[j, cy] = F[j, cy].copy(), F[i, cy].copy()
                    if r.random() < .5: F = F.T.copy()
            else: F = d.disfraza(d.grupo(g), r); n = len(F)
            f = lambda x, y: int(F[x, y]); T = telescopio(f, n); a += T is not None and not (T == F).all(); T = telescopio(f, n, 1, 8, r); b += T is not None and not (T == F).all()
        print(' ', g, a, b, flush=True)
    print('ruido 10%, ventaja 3: grupo, observaciones medias, exactas/40, acierto; rivales con las mismas observaciones: tabla, latina')
    for g in ('Z16', 'Z2x2x2x2', 'Z4x4', 'Z31', 'Z2x2x2x2x2'):
        G = d.grupo(g); n = len(G); Q = []; ok = 0; A = [[], [], []]
        for _ in range(40):
            F = d.disfraza(G, r); f = d.Mundo(F, .1, r); T = telescopio(f, n, 3); Q.append(f.q); ok += T is not None and (T == F).all(); A[0].append(0 if T is None else (T == F).mean())
            s = np.concatenate([r.permutation(n * n) for _ in range(1 + f.q // n ** 2)])[:f.q]; h = d.Mundo(F, .1, r); D = np.array([(k // n, k % n, h(k // n, k % n)) for k in s]); A[1].append((d.tabla(D, n) == F).mean()); A[2].append((d.latina(D, n) == F).mean())
        print(' ', g, f'{np.mean(Q):.0f} de {n*n} celdas', f'{ok}/40', *[f'{np.mean(q):.3f}' for q in A], flush=True)
