"""26. Analogias entre mundos con estado. Mundo = (T, sal): T[estado][letra], sal[estado], empieza en 0.
Uso: 26_escalera.py exhaustivo n k | azar n k cuantos | cerradura | especiales"""
import sys, itertools as it, math, random
def local(T, sal, g):
    "g: dict letra->letra. None si g es analogia local de A consigo mismo; si no, las palabras que la desmienten"
    vis = {(0, 0): ()}; col = [(0, 0)]; f = {}; b = {}
    for s, t in col:
        w = vis[s, t]; x, y = sal[s], sal[t]
        if x in f and f[x][0] != y: return f[x][1], w
        if y in b and b[y][0] != x: return b[y][1], w
        f.setdefault(x, (y, w)); b.setdefault(y, (x, w))
        for a in g:
            z = (T[s][a], T[t][g[a]])
            if z not in vis: vis[z] = w + (a,); col.append(z)
def peldano(T, sal, k, S, N, G):
    "None si S -> S+N no es valido; si lo es, las palabras W que bastan"
    W = set(); M = []; R = {tuple(p[a] for a in S + N) for p in G}
    for c in it.permutations([a for a in range(k) if a not in S], len(N)):
        if S + c in R: continue
        r = local(T, sal, dict(zip(S + N, S + c)))
        if r is None: return None
        W.update(w for w in r if w); M.append(dict(zip(S + N, S + c)))
    # sobran palabras: se quitan, empezando por las que menos desmienten, mientras todas las falsas sigan desmentidas
    mata = lambda V, g: patron(sum((traza(T, sal, w) for w in V), [])) != patron(sum((traza(T, sal, [g[a] for a in w]) for w in V), []))
    V = sorted(W, key=lambda w: (sum(mata([w], g) for g in M), w))
    for w in list(V):
        X = [v for v in V if v != w]
        if X and all(mata(X, g) for g in M): V = X
    return V
def escalera(T, sal, k):
    "minimiza (anchura maxima, coste garantizado). Devuelve anchura, coste, peldanos, G, homogeneo"
    G = [p for p in it.permutations(range(k)) if local(T, sal, dict(enumerate(p))) is None]
    mejor = {(): (0, 0, [])}; homo = True
    for m in range(k):
        for S in it.combinations(range(k), m):
            for r in range(1, k - m + 1):
                for N in it.combinations([a for a in range(k) if a not in S], r):
                    W = peldano(T, sal, k, S, N, G)
                    if W is None: homo &= r > 1; continue
                    if S not in mejor: continue
                    an, co, E = mejor[S]; q = tuple(sorted(S + N)); v = (max(an, r), co + len(W) * (math.perm(k - m, r) - 1), E + [(S, N, W)])
                    if q not in mejor or v[:2] < mejor[q][:2]: mejor[q] = v
    return mejor[tuple(range(k))] + (G, homo)
def traza(T, sal, w):
    s = 0; o = [sal[0]]
    for a in w: s = T[s][a]; o.append(sal[s])
    return o
def patron(L): d = {}; return [d.setdefault(x, len(d)) for x in L]
def sube(T, sal, k, E, caja):
    "el algoritmo: caja(palabra)->salidas de un episodio es el mundo nuevo. Devuelve analogia y episodios"
    h = {}; n = 0
    for S, N, W in E:
        C = list(it.permutations([u for u in range(k) if u not in h.values()], len(N))); quiere = patron(sum((traza(T, sal, w) for w in W), []))
        for i, c in enumerate(C):
            q = {**h, **dict(zip(N, c))}
            if not W or i == len(C) - 1: break
            n += len(W)
            if patron(sum((caja([q[a] for a in w]) for w in W), [])) == quiere: break
        h = q
    return h, n
def comprueba(T, sal, k, r):
    an, co, E, G, homo = escalera(T, sal, k); n = len(T); peor = 0
    # homogeneo <=> toda analogia local se prolonga
    ext = all(local(T, sal, dict(zip(S, c))) is not None or c in {tuple(p[a] for a in S) for p in G} for m in range(1, k + 1) for S in it.combinations(range(k), m) for c in it.permutations(range(k), m))
    assert ext == homo
    for p in it.permutations(range(k)):               # B(w) = sigma(A(p(w)))
        sg = {x: y for x, y in zip(sorted(set(sal)), r.sample(range(9), len(set(sal))))}
        h, c = sube(T, sal, k, E, lambda w: [sg[x] for x in traza(T, sal, [p[u] for u in w])]); peor = max(peor, c)
        assert local(T, sal, {a: p[h[a]] for a in range(k)}) is None and c <= co
    return an, co, peor, len(G), homo
def cerradura(k, r):
    T = [[r + 1] * k for _ in range(r + 2)]
    for i in range(r): T[i][i] = i + 1
    T[r] = [r] * k; return T, [0] * r + [1, 0]
def especiales(k): return [[1, 2] + [0] * (k - 2), [1, 3] + [1] * (k - 2), [3, 2] + [2] * (k - 2), [3] * k], [0, 0, 0, 1]
if __name__ == '__main__':
    r = random.Random(26); m = sys.argv[1]
    if m in ('exhaustivo', 'azar'):
        n, k = int(sys.argv[2]), int(sys.argv[3]); cu = {}; tot = 0; hm = 0; pc = 0
        def todos():
            if m == 'exhaustivo':
                for t in it.product(range(n), repeat=n * k):
                    for s in it.product(range(2), repeat=n): yield [list(t[i * k:i * k + k]) for i in range(n)], list(s)
            else:
                for _ in range(int(sys.argv[4])): yield [[r.randrange(n) for _ in range(k)] for _ in range(n)], [r.randrange(2) for _ in range(n)]
        for T, s in todos():
            a, c, p, g, h = comprueba(T, s, k, r); tot += 1; hm += h; e = a if g < math.factorial(k) else 0; cu[e] = cu.get(e, 0) + 1; pc = max(pc, p)
        print(m, n, k, '| mundos', tot, '| anchura (0 = todas las letras iguales):', dict(sorted(cu.items())), '| homogeneos', hm, '| peor gasto real', pc, '| fallos del teorema 0')
    if m == 'cerradura':
        for k, q in ((3, 2), (3, 3), (4, 2), (4, 3), (4, 4), (5, 2), (5, 3)):
            a, c, p, g, h = comprueba(*cerradura(k, q), k, r); print('k', k, 'r', q, '| anchura', a, '| peor gasto', p, '| (k)_r - 1 =', math.perm(k, q) - 1); assert (a, p) == (q, math.perm(k, q) - 1)
    if m == 'especiales':
        for k in (3, 4, 5):
            a, c, p, g, h = comprueba(*especiales(k), k, r); print('k', k, '| anchura', a, '| peor gasto de la escalera', p, '| con episodios que mezclan todas las letras: 2')
