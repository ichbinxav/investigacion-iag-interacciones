"""Refutacion, resto: ocho (certificado del revisor frente al propio metodo de PHI) | q25 | campo | q27 | mitad"""
import numpy as np, random, math, itertools, sys, statistics as st
from time import perf_counter as T, process_time as C
np.seterr(all='ignore'); parte = sys.argv[1]; O = '/private/tmp/claude-501/s/366774785156/scratchpad/phi_zip/PHI_RESEARCH/originals/'
if parte == 'ocho':
    # Mapa de radio 3 (52.277 estados, el de PHI-108..110) + busqueda desde el objetivo: optimo demostrado hasta 6 puertas
    n = 8; M = 255; S = [(8*i, 8*j) for i in range(n) for j in range(n) if i != j]; I = sum(1 << (9*i) for i in range(n))
    def bola(r):
        d = {I: 0}; f = [I]
        for k in range(r):
            x = []
            for a in f:
                for i, j in S:
                    b = a ^ (((a >> j) & M) << i)
                    if b not in d: d[b] = k+1; x.append(b)
            f = x
        return d
    t = C(); D = bola(3); tm = C()-t; print('mapa radio 3:', len(D), 'estados,', f'{tm:.2f} s CPU')
    def optimo(t):
        """distancia exacta si es <=6; None si es >6 (y entonces >=7 queda demostrado)"""
        if t in D: return D[t]
        vis = {t}; f = [t]
        for k in range(1, 4):
            x = []; mejor = 99
            for a in f:
                for i, j in S:
                    b = a ^ (((a >> j) & M) << i)
                    if b not in vis:
                        vis.add(b); x.append(b); q = D.get(b)
                        if q == 3: return k+3          # a radio k-1 no se toco nada, asi que k+3 es el minimo
                        assert q is None
            f = x
        return None
    r = random.Random(108); rev = {3: 98, 4: 85, 5: 60, 6: 41, 8: 14, 10: 6}
    for L, N in ((3, 100), (4, 100), (5, 100), (6, 40), (8, 8)):
        o = []; t = C()
        for _ in range(N):
            a = I
            for _ in range(L): i, j = r.choice(S); a ^= ((a >> j) & M) << i
            o.append(optimo(a))
        t = C()-t; print(f'palabras de {L}: optimo demostrado en {sum(x is not None for x in o)}/{N} (certificado del revisor: {rev[L]}/100); {1e3*t/N:.1f} ms cada una sin contar el mapa')
if parte == 'q25':
    g = {}; exec(open(O+'iag_q23_q25.py').read().split('H=np.array(')[0], g); H = np.array(list(g['bank']), np.int64); ban = set(g['bank']); r = np.random.default_rng(77); p = 17; memo = {}
    def ident(f):
        ids = np.arange(len(H)); us = []
        while len(ids) > 1:
            c = tuple((j, int(f[j])) for j in us)
            if c not in memo:
                b = []
                for j in range(p):
                    if j in us: b.append(9e9); continue
                    h = np.bincount(H[ids, j], minlength=p); h = h[h > 0]; b.append(float((h*np.log(h)).sum()))
                memo[c] = int(np.argmin(b))
            j = memo[c]; us.append(j); ids = ids[H[ids, j] == f[j]]
        return (ids[0] if len(ids) else None), us
    q = [len(ident(H[i])[1]) for i in r.choice(len(H), 1500, replace=False)]; ac = n = 0; dt = {4: 0, 8: 0, 12: 0}
    while n < 1500:
        f = H[r.integers(len(H))].copy(); j = r.integers(p); f[j] = (f[j]+r.integers(1, p)) % p
        if tuple(f) in ban: continue
        n += 1; h, us = ident(f)
        if h is None:
            for k in dt: dt[k] += 1
            continue
        ac += 1; l = [j for j in range(p) if j not in us]; e = int((H[h][l] != f[l]).sum())
        for k in dt: m = min(k, len(l)); dt[k] += 1-math.comb(len(l)-e, m)/math.comb(len(l), m)
    print('hipotesis', len(H), 'preguntas medias dentro', np.mean(q), '| un punto cambiado: aceptadas sin comprobar', ac/n, '| deteccion con lecturas extra', {k: round(v/n, 3) for k, v in dt.items()})
if parte == 'campo':
    r = np.random.default_rng(12)
    for a, b in ((0, 1), (-.5, .5), (-.1, .1), (0, .5)):
        u = r.uniform(a, b, (4000, 32)); 
        for _ in range(3000): u = .78*u+.15*(np.roll(u, 1, 1)+np.roll(u, -1, 1))-.08*u*u; u = np.clip(u, -1e6, 1e6)
        print('inicio en', (a, b), 'escapan', int((u.min(1) < -1e3).sum()), 'acaban en 1:', int((np.abs(u-1).max(1) < 1e-3).sum()), 'de 4000')
if parte == 'q27':
    r = np.random.default_rng(5); n = 32
    for s in (0, 1e-6, 1e-4, 1e-2):
        e = []; e2 = []
        for _ in range(60):
            Q = np.linalg.qr(r.normal(size=(n, n)))[0]; A = Q@np.diag(r.uniform(-2, 2, n))@Q.T; Z = r.normal(size=(n, n))*s; U = np.linalg.eigh(A+(Z+Z.T)/2)[1]; c_ = Q@np.diag(r.normal(size=n))@Q.T
            d = np.einsum('ij,ij->j', U, c_@U)+s*r.normal(size=n); e.append(np.linalg.norm((U*d)@U.T-c_)/np.linalg.norm(c_)); W = r.normal(size=(n, n))*s; W = np.triu(W)+np.triu(W, 1).T; e2.append(np.linalg.norm(W)/np.linalg.norm(c_))
        print('ruido', s, 'error mediano con base aprendida', np.median(e), ' midiendolo todo', np.median(e2))
if parte == 'mitad':
    p = 1009; F = ((1, 1), (2, 0), (3, 0)); inv = [(pow(a, -1, p), -b*pow(a, -1, p) % p) for a, b in F]; pon = lambda g, s: (g[0]*s[0] % p, (g[0]*s[1]+g[1]) % p)
    r = random.Random(42); ob = []
    for _ in range(40):
        s = (1, 0)
        for _ in range(12): s = pon(F[r.randrange(3)], s)
        ob.append(s)
    for rad in range(4, 10):
        e = 0; D = {(1, 0): 0}; f = [(1, 0)]
        for k in range(rad):
            x = []
            for s in f:
                for g in F:
                    e += 1; b = pon(g, s)
                    if b not in D: D[b] = k+1; x.append(b)
            f = x
        base = e; ds = []
        for t in ob:
            if t in D: ds.append(D[t]); continue
            vis = {t}; f = [t]; k = 0; h = None
            while h is None:
                k += 1; x = []
                for s in f:
                    for g in inv:
                        e += 1; b = pon(g, s)
                        if b in D: h = k+D[b]; break
                        if b not in vis: vis.add(b); x.append(b)
                    if h is not None: break
                f = x
            ds.append(h)
        print('radio compartido', rad, 'evaluaciones', e, '(bola', base, ') distancia total', sum(ds))
