"""Comprobaciones exhaustivas: (1) ciclo largo contra dos cortos; (2) pegar en caliente depende del orden y pierde casillas."""
import itertools, collections, sys
def cic(ls):                       # tabla binaria: 1 donde hay arista de una union de ciclos de longitud 2l
    n = sum(ls); T = [[0] * n for _ in range(n)]; b = 0
    for l in ls:
        for i in range(l): T[b + i][b + i] = T[b + i][b + (i + 1) % l] = 1
        b += l
    return T
memo = {}
def can(pat):
    if pat in memo: return memo[pat]
    R = max(p[0] for p in pat) + 1; C = max(p[1] for p in pat) + 1; g = [[2] * C for _ in range(R)]
    for a, b, v in pat: g[a][b] = v
    memo[pat] = r = min(tuple(sorted(zip(*(g[i] for i in p)))) for p in itertools.permutations(range(R))); return r
def baraja(T, r):
    n = len(T); K = collections.Counter()
    for S in itertools.combinations(range(n * n), r):
        f, c, o = {}, {}, []
        for x in S: a, b = divmod(x, n); o.append((f.setdefault(a, len(f)), c.setdefault(b, len(c)), T[a][b]))
        K[tuple(o)] += 1
    D = collections.Counter()
    for k, v in K.items(): D[can(k)] += v
    return D
for n, rs in ((4, (1, 2, 3, 4)), (6, (3, 4, 5))):
    A, B = cic([n]), cic([n // 2] * 2)
    for r in rs: print(f'n={n} r={r} misma baraja: {baraja(A, r) == baraja(B, r)}', flush=True)
# (2) todas las ternas de tablas parciales con dueno comun, F x C con m salidas
def ternas(F, C, m, ren):
    N = F * C; T = list(itertools.product(range(m), repeat=N)); ix = {t: i for i, t in enumerate(T)}; nT = len(T)
    G = [([p[a] * C + q[b] for a in range(F) for b in range(C)], s) for p in itertools.permutations(range(F)) for q in itertools.permutations(range(C)) for s in (itertools.permutations(range(m)) if ren else [tuple(range(m))])]
    im = [sum({1 << ix[tuple(s[t[i]] for i in p)] for p, s in G}) for t in T]; PA = list(itertools.product([*range(m), None], repeat=N))
    W = {q: sum(1 << i for i, t in enumerate(T) if all(a is None or a == b for a, b in zip(q, t))) for q in PA}; ml = {}
    def orb(w):
        r = 0
        for i in range(nT):
            if w >> i & 1: r |= im[i]
        return r
    def lee(w):
        if w not in ml: L = [T[i] for i in range(nT) if w >> i & 1]; ml[w] = tuple(L[0][j] if len({t[j] for t in L}) == 1 else None for j in range(N))
        return ml[w]
    dq = {}
    for x in sorted(PA, key=lambda x: sum(a is not None for a in x)): dq.setdefault(orb(W[x]), x)
    OO = list(dq); tot = orden = pierde = mal = 0; ej = None; k = lambda t: sum(x is not None for x in t); vis = set()
    for P in PA:
        cl = min(tuple(P[p[i]] if P[p[i]] is None else s[P[p[i]]] for i in range(N)) if 0 else tuple(-1 if P[p[i]] is None else s[P[p[i]]] for i in range(N)) for p, s in G)
        if cl in vis: continue
        vis.add(cl)
        for q in OO:
            wq = W[P] & q
            if not wq: continue
            aq = W[lee(wq)]
            for r in OO:
                z = wq & r
                if not z: continue
                tot += 1; per = lee(z); ca = lee(aq & r); cb = lee(W[lee(W[P] & r)] & q); mal += any(a is not None and a != b for a, b in zip(ca, per)); orden += ca != cb
                if k(ca) < k(per): pierde += 1; ej = ej or (P, dq[q], dq[r], ca, per)
    print(f'{F}x{C} m={m} renombra_salidas={ren}: ternas {tot}, dependen del orden {orden}, pegar en caliente completa menos {pierde}, contradice {mal}; ejemplo {ej}', flush=True)
ternas(2, 2, 2, 1); ternas(2, 2, 2, 0); ternas(2, 3, 2, 0); ternas(2, 3, 2, 1); ternas(2, 2, 3, 1)
