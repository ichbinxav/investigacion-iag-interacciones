"""Comprueba 33.md. Uso: python 33_comprueba.py exhaustivo|codigos|universo"""
import sys, itertools, random
import numpy as np

def tabla(nx):
    """D[S] = preguntas en el peor caso para identificar la ley dentro de S (S = mascara de funciones {0..nx-1}->{0,1})"""
    F = 1 << nx
    uno = [sum(1 << f for f in range(F) if f >> x & 1) for x in range(nx)]
    D = [0] * (1 << F)
    for S in range(1, 1 << F):
        if S & (S - 1) == 0: continue
        m = 99
        for u in uno:
            a = S & u; b = S ^ a
            if a and b: m = min(m, 1 + max(D[a], D[b]))
        D[S] = m
    return D

def exhaustivo():
    for nx, tope in ((3, 8), (4, 7)):
        D = tabla(nx); pares = justos = malos = 0; clases = 0; ahorro = {}
        for S in range(1, len(D)):
            n = bin(S).count('1')
            if n < 2 or n > tope: continue
            clases += 1; mejor = 99
            T = (S - 1) & S
            while T:
                U = S ^ T
                if T > U:
                    pares += 1
                    s = D[T] + D[U] + 2
                    malos += D[S] + 1 > s; justos += D[S] + 1 == s
                    mejor = min(mejor, max(D[T], D[U]))
                T = (T - 1) & S
            assert (D[S] + 2) // 2 - 1 <= mejor <= D[S] - 1
            ahorro[(D[S], mejor)] = ahorro.get((D[S], mejor), 0) + 1
        print('puntos', nx, 'clases', clases, 'particiones', pares, 'violan T1', malos, 'igualdad', justos)
        print('  (D sin palabra, D con 1 bit): clases', dict(sorted(ahorro.items())))

def hace_D(nx):
    memo = {}
    def D(S):
        if len(S) < 2: return 0
        if S in memo: return memo[S]
        m = 99
        for x in range(nx):
            a = tuple(f for f in S if f >> x & 1)
            if 0 < len(a) < len(S):
                b = tuple(f for f in S if not f >> x & 1)
                m = min(m, 1 + max(D(a), D(b)))
        memo[S] = m
        return m
    return D

def codigos():
    """Una palabra de 1 bit: la mejor para ahorrar, la que junta leyes parecidas, la que junta distintas, y la que sale de probar cambios de uno en uno."""
    r = random.Random(33); nx = 7
    pocos = [f for f in range(1 << nx) if bin(f).count('1') <= 2]
    for nombre, saco in (('cualquiera', list(range(1 << nx))), ('raras (0 a 2 unos)', pocos)):
        t = dict(sola=0, mejor=0, parecidas=0, distintas=0, emerge=0, atascos=0); R = 150
        for _ in range(R):
            S = tuple(sorted(r.sample(saco, 10))); D = hace_D(nx); t['sola'] += D(S)
            L = []
            for m in range(1, 512):
                A = tuple(S[i] for i in range(10) if m >> i & 1); B = tuple(S[i] for i in range(10) if not m >> i & 1)
                if len(A) != 5: continue
                h = sum(bin(a ^ b).count('1') for X in (A, B) for a, b in itertools.combinations(X, 2))
                L.append((max(D(A), D(B)), h))
            libre = min(max(D(tuple(S[i] for i in range(10) if m >> i & 1)), D(tuple(S[i] for i in range(10) if not m >> i & 1))) for m in range(1, 512))
            hs = [h for _, h in L]
            t['mejor'] += libre
            t['parecidas'] += np.mean([d for d, h in L if h == min(hs)]); t['distintas'] += np.mean([d for d, h in L if h == max(hs)])
            c = [r.random() < .5 for _ in S]
            v = lambda c: sorted((D(tuple(s for s, q in zip(S, c) if q)), D(tuple(s for s, q in zip(S, c) if not q))), reverse=True)
            while True:
                for i in r.sample(range(10), 10):
                    c2 = c[:]; c2[i] = not c2[i]
                    if v(c2) < v(c): c = c2; break
                else: break
            t['emerge'] += v(c)[0]; t['atascos'] += v(c)[0] > libre
        print(nombre, {k: round(x / R, 3) for k, x in t.items()})

NX, P = 64, 17
def universo():
    """y = a x + b (mod 17), y en UN punto escondido c sale una unidad mas. 18496 leyes."""
    rng = np.random.default_rng(33); xs = np.arange(NX)
    a, b, c = [z.ravel() for z in np.meshgrid(np.arange(P), np.arange(P), xs, indexing='ij')]
    Y = ((a[:, None] * xs + b[:, None] + (c[:, None] == xs)) % P).astype(np.int8)
    N = len(Y)
    def cuesta(h, V, activo):
        n = 0; orden = rng.integers(0, NX, 5000)
        while len(V) > 1:
            if activo:
                sub = V if len(V) < 700 else rng.choice(V, 700, replace=False)
                C = np.stack([(Y[sub] == y).sum(0) for y in range(P)])
                m = C.max(0); 
                if m.min() == len(sub): m = np.array([np.bincount(Y[V, x], minlength=P).max() for x in range(NX)])
                x = int(rng.choice(np.flatnonzero(m == m.min())))
            else: x = orden[n]
            V = V[Y[V, x] == Y[h, x]]; n += 1
        return n
    def certifica(h, g):
        """B recibe 'es g' sin fiarse; la verdad es h. Devuelve preguntas y si lo acepta."""
        V = np.arange(N); n = 0
        while len(V) > 1:
            m = (Y[V] == Y[g]).sum(0); x = int(m.argmin()); n += 1
            if Y[h, x] != Y[g, x]: return n, False
            V = V[Y[V, x] == Y[g, x]]
        return n, True
    H = rng.integers(0, N, 40); todo = np.arange(N)
    print('palabra | elige: media, peor | mira al azar: media')
    base = None
    for nom, blo in [('nada', lambda h: todo)] + [(f'{k} bits de lo escondido', lambda h, k=k: todo[c % 2**k == c[h] % 2**k]) for k in (1, 2, 3, 4, 6)] + [('8 bits: la recta entera', lambda h: todo[(a == a[h]) & (b == b[h])])]:
        A = [cuesta(h, blo(h), True) for h in H]; Q = [cuesta(h, blo(h), False) for h in H]
        print(f'{nom:26s} {np.mean(A):6.1f} {max(A):4d} {np.mean(Q):8.1f}')
        if base is None: base = np.mean(A)
    v = [certifica(h, h) for h in H]; assert all(ok for _, ok in v)
    G = rng.integers(0, N, 40); f = [certifica(h, g) for h, g in zip(H, G) if h != g]; assert not any(ok for _, ok in f)
    print('ley entera sin fiarse, verdadera: media', np.mean([n for n, _ in v]), 'peor', max(n for n, _ in v))
    print('ley entera falsa al azar: observaciones perdidas, media', np.mean([n for n, _ in f]), 'peor', max(n for n, _ in f))
    cas = [certifica(h, int(np.flatnonzero((a == a[h]) & (b == b[h]) & (c == (c[h] + 7) % NX))[0])) for h in H]; assert not any(ok for _, ok in cas)
    print('ley falsa casi igual (solo falla el punto escondido): perdidas, media', np.mean([n for n, _ in cas]), 'peor', max(n for n, _ in cas))

globals()[sys.argv[1]]()
