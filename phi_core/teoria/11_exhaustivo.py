"""11. Torres de piezas: comprobacion exhaustiva en casos pequenos.
Ley = fila de p casillas. Pieza = fila con huecos (-1). Fabrica = pieza que se usa para definir otra pieza.
Uso: 11_exhaustivo.py saturacion | arboles | gana [un|varios]"""
import sys, itertools as it, math, random, numpy as np, numba as nb
def mcg(a, b): return tuple(x if x == y else -1 for x, y in zip(a, b))
def rondas(F):
    "cierre por parejas; devuelve (conjunto cerrado, rondas que anadieron algo)"
    C = set(F); n = 0
    while True:
        N = {mcg(a, b) for a, b in it.combinations(C, 2)} - C
        if not N: return C, n
        C |= N; n += 1
R_ = random.Random(3)
def debajo(u, v): return u != v and all(x == -1 or x == y for x, y in zip(u, v))
@nb.njit
def tabla(n, m, K, B, c, r, d, varios):
    """G[S] = bits que ahorra el conjunto de piezas S (mascara). B[x] = mascara de piezas estrictamente debajo de x; x<m piezas, x>=m filas.
    K[x] = mascara de casillas fijas. varios=0: cada cosa se escribe con una pieza como mucho; 1: con las que quiera"""
    G = np.zeros(1 << m, nb.int64)
    pc = np.zeros(1 << 8, nb.int64)
    for i in range(1, 256): pc[i] = pc[i >> 1] + (i & 1)
    for S in range(1 << m):
        g = 0
        for x in range(n):
            if x < m:
                if not (S >> x) & 1: continue
                g -= c * pc[K[x]] + d
            D = S & B[x]; best = 0
            if varios:
                U = D
                while U:
                    cu = 0; q = 0
                    for v in range(m):
                        if (U >> v) & 1: cu |= K[v]; q += 1
                    best = max(best, c * pc[cu] - r * q); U = (U - 1) & D
            else:
                for v in range(m):
                    if (D >> v) & 1: best = max(best, c * pc[K[v]] - r)
            g += best
        G[S] = g
    return G
@nb.njit
def cuatro(MT, fi):
    H = np.zeros(8, nb.int64)
    for z in range(1, 1 << 16):
        E = np.zeros(81, nb.boolean)
        for i in range(16):
            if z >> i & 1: E[fi[i]] = True
        k = 0
        while True:
            L = np.nonzero(E)[0]; nuevo = False
            for i in L:
                for j in L:
                    if not E[MT[i, j]]: E[MT[i, j]] = True; nuevo = True
            if not nuevo: break
            k += 1
        H[k] += 1
    return H
@nb.njit
def mira(G, m):
    "(pares S,u,v con sinergia; mayor sinergia; conjuntos S atascados con un superconjunto mejor; mayor hueco; voraz; optimo)"
    si = 0; ms = 0; at = 0; mh = 0; N = 1 << m
    for S in range(N):
        for u in range(m):
            if (S >> u) & 1: continue
            for v in range(u + 1, m):
                if (S >> v) & 1: continue
                x = G[S | 1 << u | 1 << v] - G[S | 1 << u] - G[S | 1 << v] + G[S]
                if x > 0: si += 1; ms = max(ms, x)
    M = G.copy()
    for b in range(m):
        for S in range(N):
            if not (S >> b) & 1: M[S] = max(M[S], M[S | 1 << b])
    for S in range(N):
        if M[S] > G[S]:
            ok = False
            for u in range(m):
                if not (S >> u) & 1 and G[S | 1 << u] > G[S]: ok = True
            if not ok: at += 1; mh = max(mh, M[S] - G[S])
    S = 0
    while True:
        b = -1; bg = G[S]
        for u in range(m):
            if not (S >> u) & 1 and G[S | 1 << u] > bg: bg = G[S | 1 << u]; b = u
        if b < 0: break
        S |= 1 << b
    return si, ms, at, mh, G[S], G.max()
def caso(F, c, r, d, varios):
    C, _ = rondas(F); P = sorted(x for x in C - set(F) if any(y != -1 for y in x)); T = P + list(F); m = len(P)
    lam = all(debajo(a, b) or debajo(b, a) for f in F for a, b in it.combinations([q for q in P if debajo(q, f)], 2))
    K = np.array([sum(1 << i for i, y in enumerate(x) if y != -1) for x in T]); B = np.array([sum(1 << i for i, q in enumerate(P) if debajo(q, x)) for x in T])
    return P, lam, (tabla(len(T), m, K, B, c, r, d, varios) if 0 < m <= 11 else None)
def arbol(R, p, hijos):
    "filas anidadas: un arbol de familias; bajo cada nudo se fijan casillas nuevas y los hijos difieren en todas ellas"
    F = []
    def baja(pre, resto):
        if not resto: F.append(tuple(pre)); return
        k = R.randint(1, len(resto)); q = R.randint(2, hijos)
        for h in range(q):
            f = list(pre)
            for i in resto[:k]: f[i] = h
            baja(f, resto[k:])
    o = list(range(p)); R.shuffle(o); k = R.randint(0, p - 2); f = [0] * p; baja(f, o[k:]); return F
if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'grande':
        import time; t0 = time.time(); R = random.Random(1); n = si_ = at_ = pe = 0; q = 1.; ej = None
        while time.time() - t0 < 40:
            F = arbol(R, 8, 3); r = R.choice((1, 3, 5, 9)); d = R.choice((0, 1, 6)); 
            if len(F) > 40: continue
            P, lam, G = caso(F, 4, r, d, 0)
            if G is None or not lam: continue
            si, ms, at, mh, vo, op = mira(G, len(P)); n += 1; si_ += si > 0; at_ += at > 0
            if op > 0 and vo < op: pe += 1; q, ej = min((q, ej), (vo / op, (F, r, d)), key=lambda z: z[0])
        print('anidadas al azar, 8 casillas:', n, 'sinergia', si_, 'barrera', at_, 'voraz peor', pe, 'peor cociente', round(q, 3), ej)
    if a == 'saturacion':
        for p in (2, 3):
            V = list(it.product((0, 1), repeat=p)); peor = {}; n = mal = 0
            for z in range(1, 1 << len(V)):
                C, k = rondas([v for i, v in enumerate(V) if z >> i & 1]); n += 1; peor[k] = peor.get(k, 0) + 1; mal += k > math.ceil(math.log2(p))
            print('p', p, 'conjuntos', n, 'rondas', dict(sorted(peor.items())), 'cota', math.ceil(math.log2(p)), 'fallos', mal, flush=True)
        T = list(it.product((-1, 0, 1), repeat=4)); ix = {t: i for i, t in enumerate(T)}; MT = np.array([[ix[mcg(a, b)] for b in T] for a in T]); fi = np.array([ix[v] for v in it.product((0, 1), repeat=4)])
        print('p 4, los 65535 conjuntos: rondas', cuatro(MT, fi).tolist(), 'cota 2', flush=True)
        for p in (3, 4, 5, 7, 8): print('testigo p', p, 'rondas', rondas([(0,) * p] + [tuple(int(i == j) for j in range(p)) for i in range(p)])[1], "cota", math.ceil(math.log2(p)))
    if a == 'arboles':
        R = random.Random(0)
        def ar(h): return R.choice('ab') if h == 0 or R.random() < .3 else (R.choice('fg'), ar(h - 1), ar(h - 1))
        def lgg(s, t, M):
            if s == t: return s
            if isinstance(s, tuple) and isinstance(t, tuple) and s[0] == t[0] and len(s) == len(t): return (s[0],) + tuple(lgg(x, y, M) for x, y in zip(s[1:], t[1:]))
            return M.setdefault((s, t), ('?', len(M)))
        def canon(t, M):
            if isinstance(t, tuple) and t[0] == '?': return ('?', M.setdefault(t, len(M)))
            return (t[0],) + tuple(canon(x, M) for x in t[1:]) if isinstance(t, tuple) else t
        def tam(t): return 1 if isinstance(t, str) or t[0] == '?' else 1 + sum(map(tam, t[1:]))
        n = mal = 0; h = {}
        for _ in range(3000):
            C = {ar(3) for _ in range(R.randint(2, 7))}; N = max(map(tam, C)); k = 0
            while True:
                Q = {canon(lgg(x, y, {}), {}) for x, y in it.combinations(sorted(C, key=str), 2)} - C
                if not Q or len(C) > 150: break
                C |= Q; k += 1
            n += 1; h[k] = h.get(k, 0) + 1; mal += k > math.ceil(math.log2(N + 1))
        print('arboles con huecos repetidos:', n, 'rondas', dict(sorted(h.items())), 'fallos de la cota', mal)
    if a == 'ley':                                                  # conservacion y techo, tambien con familias cruzadas
        n = mf = mh = 0; mx = 0.
        for p, vals, tm in ((3, 2, 6), (4, 2, 5), (3, 3, 4)):
            V = list(it.product(range(vals), repeat=p))
            for q in range(2, tm + 1):
                for F in it.combinations(V, q):
                    if F[0] != V[0]: continue
                    for r, d in ((1, 0), (1, 1), (3, 1)):
                        P, lam, G = caso(F, 4, r, d, 0)
                        if G is None: continue
                        T = P + list(F); sg = [4 * sum(y >= 0 for y in x) - r for x in P]; op = int(G.max()); m = len(P)
                        for S in {int(G.argmax()), *R_.sample(range(1 << m), min(8, 1 << m))}:
                            I = [i for i in range(m) if S >> i & 1]; h = dict.fromkeys(I, 0); ma = {}
                            for x in I + list(range(m, len(T))):
                                D = [i for i in I if debajo(P[i], T[x])]
                                if D: b = max(D, key=lambda i: (sg[i], i)); h[b] += 1; ma[x] = b
                            n += 1; mf += sum((h[i] - 1) * sg[i] - r - d for i in I) != G[S] or sum(h.values()) - len(I) > len(F) - 1
                            if I and all(G[S ^ 1 << i] < G[S] for i in I):   # todas las piezas de S son utiles
                                for i in I:
                                    L = 1; x = i
                                    while x in ma: x = ma[x]; L += 1
                                    z = L / math.sqrt((len(F) - 1) * p * 4 / (r + d)); mx = max(mx, z); mh += z >= 1
        print('conjuntos de piezas', n, 'ley de conservacion falla', mf, 'techo roto', mh, 'maximo altura/techo', round(mx, 3))
    if a == 'gana':
        varios = int(sys.argv[2] == 'varios')
        for p, vals, tm in ((3, 2, 6), (4, 2, 5), (3, 3, 4)):
            V = list(it.product(range(vals), repeat=p)); R = {True: [0] * 7 + [1.], False: [0] * 7 + [1.]}; ej = {}
            for n in range(2, tm + 1):
                for F in it.combinations(V, n):
                    if F[0] != V[0]: continue                              # por simetria, la primera fila es 00..0
                    for r in (1, 3, 5):
                        P, lam, G = caso(F, 4, r, 1, varios)
                        if G is None: continue
                        si, ms, at, mh, vo, op = mira(G, len(P)); q = R[lam]; q[0] += 1; q[1] += si > 0; q[2] = max(q[2], ms); q[3] += at > 0; q[4] = max(q[4], mh); q[5] += vo < op; q[6] += op > 0
                        if op > 0: q[7] = min(q[7], vo / op)
                        if at and lam not in ej: ej[lam] = (F, 'r', r, P, G.tolist() if len(G) < 20 else '')
            for l in (True, False): print('p', p, 'valores', vals, 'hasta', tm, 'filas |', 'anidadas' if l else 'cruzadas', '| casos', R[l][0], 'con sinergia', R[l][1], '(max', R[l][2], ') con barrera', R[l][3], '(hueco', R[l][4], ') voraz peor', R[l][5], 'de', R[l][6], 'peor cociente', round(R[l][7], 3), flush=True)
            print('  primer ejemplo de barrera', ej, flush=True)
