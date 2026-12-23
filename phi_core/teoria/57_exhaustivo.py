"""Comprueba los teoremas de 57.md en casos pequenos, sin muestreo. Uno a uno: python 57_exhaustivo.py [unarias|circuitos|permutaciones|sello]"""
import sys, itertools as it, numpy as np, collections, random
INF = 10**6
def bola(gen, n):
    "coste (largo de la cadena mas corta) de cada funcion total de {0..n-1}"
    d = {tuple(range(n)): 0}; q = collections.deque(d)
    while q:
        f = q.popleft()
        for g in gen:
            h = tuple(g[x] for x in f)
            if h not in d: d[h] = d[f] + 1; q.append(h)
    return d
def subs(n): return [S for k in range(1, n + 1) for S in it.combinations(range(n), k)]
def perfil(d, todas, SS):
    "matriz [conducta, S] = coste minimo de una cadena que coincide en S"
    R = np.full((len(todas), len(SS)), INF)
    for j, S in enumerate(SS):
        m = {}
        for f, c in d.items():
            k = tuple(f[x] for x in S); m[k] = min(c, m.get(k, INF))
        R[:, j] = [m.get(tuple(f[x] for x in S), INF) for f in todas]
    return R
def kappa(R, SS, n): return np.stack([R[:, [j for j, S in enumerate(SS) if len(S) <= m]].max(1) for m in range(1, n + 1)], 1)
def razon(a, b): return np.where(b >= INF, 1, np.where(a >= INF, INF, np.where(b == 0, 1, a / np.maximum(b, 1))))
def unarias():
    n = 4; T = list(it.product(range(n), repeat=n)); SS = subs(n); r = random.Random(1)
    for nom, B in {'todo': [(1,2,3,0),(1,0,2,3),(0,0,2,3)], 'giro+tapa': [(1,2,3,0),(0,0,2,3)], 'solo giro': [(1,2,3,0)], 'monotonas': [(0,0,1,2),(1,2,3,3),(0,1,1,3)]}.items():
        R = perfil(bola(B, n), T, SS); K = kappa(R, SS, n); mal = 0
        for i, p in enumerate(T):
            Rp = perfil(bola(B + [p], n), T, SS)
            for m in range(1, n + 1):
                J = [j for j, S in enumerate(SS) if len(S) <= m]; mal += razon(R[:, J], Rp[:, J]).max() != max(1, K[i, m - 1])
        mp = 0
        for _ in range(200):
            I = r.sample(range(len(T)), 3); Rp = perfil(bola(B + [T[i] for i in I], n), T, SS)
            for m in range(1, n + 1):
                J = [j for j, S in enumerate(SS) if len(S) <= m]; mp += razon(R[:, J], Rp[:, J]).max() != max(1, K[I, m - 1].max())
        fin = K[:, -1] < INF; ver = (K < K[:, -1:]).sum(1) + 1
        print(nom, '| componibles', fin.sum(), 'de 256 | fallos T1', mal, '| fallos T2 (200 trios)', mp, '| kappa media por m (componibles)', K[fin].mean(0).round(2), '| m que ensena toda la novedad', np.bincount(ver, minlength=n + 1)[1:], flush=True)
def circuitos():
    "2 entradas de un bit; conducta = tabla de 4 bits; programa = lineas que reutilizan valores"
    X, Y = 0b1100, 0b1010; SS = subs(4)
    def ap(g, a, b): return sum(((g >> (2 * (a >> i & 1) + (b >> i & 1))) & 1) << i for i in range(4))
    AP = [[[ap(g, a, b) for b in range(16)] for a in range(16)] for g in range(16)]
    def coste(B):
        cl = {X, Y}
        while True:
            c2 = cl | {AP[g][a][b] for g in B for a in cl for b in cl}
            if c2 == cl: break
            cl = c2
        C = [INF] * 16; C[X] = C[Y] = 0; niv = {1 << X | 1 << Y}; vis = set(niv); L = 0
        while niv and any(C[f] == INF for f in cl):
            L += 1; nu = set()
            for s in niv:
                V = [v for v in range(16) if s >> v & 1]
                for g in B:
                    for a in V:
                        for b in V:
                            t = s | 1 << AP[g][a][b]
                            if t not in vis: vis.add(t); nu.add(t); C[AP[g][a][b]] = min(C[AP[g][a][b]], L)
            niv = nu
        return C
    def per(C): return np.array([[min([C[f] for f in range(16) if all((f >> x & 1) == (q >> x & 1) for x in S)]) for S in SS] for q in range(16)])
    ig = 0; mal = 0; hue = 0
    for B in [[1], [7], [6], [8], [11], [4], [8, 14], [6, 15], [8, 6], [11, 0]]:
        R = per(coste(B)); K = kappa(R, SS, 4)
        for p in range(16):
            Rp = per(coste(B + [p]))
            for m in range(1, 5):
                J = [j for j, S in enumerate(SS) if len(S) <= m]; x = razon(R[:, J], Rp[:, J]).max(); y = max(1, K[p, m - 1]); mal += x > y; ig += x == y; hue += x < y
    print('circuitos: 10 bases x 16 piezas x 4 m | por encima de la cota', mal, '| igual', ig, '| por debajo', hue)
def permutaciones():
    for n in (4, 5, 6):
        SS = subs(n); A = [p for p in it.permutations(range(n)) if sum(p[i] > p[j] for i in range(n) for j in range(i)) % 2 == 0]
        s = [set(tuple(f[x] for x in S) for f in A) for S in SS]; nu = collections.Counter()
        for p in set(it.permutations(range(n))) - set(A): nu[min(len(S) for S, c in zip(SS, s) if tuple(p[x] for x in S) not in c)] += 1
        print('n', n, 'permutaciones impares por numero de casos que delatan que no son componibles:', dict(nu))
def sello(n=7):
    d = bola([tuple(range(1, n)) + (0,), (1, 0) + tuple(range(2, n))], n); L = sorted(d, key=d.get); r = random.Random(2); z = collections.defaultdict(list)
    for p in r.sample(L, 300):
        S = []
        for f in L:
            if all(f[x] == p[x] for x in S):
                w = [x for x in range(n) if f[x] != p[x]]
                if not w: break
                S.append(r.choice(w))
        assert d[f] == d[p]; z[d[p]].append(len(S))
    print('sello en S_7, coste: (piezas, casos medios, max)', {c: (len(v), round(np.mean(v), 2), max(v)) for c, v in sorted(z.items())})
if __name__ == '__main__':
  for f in sys.argv[1:] or ['unarias', 'circuitos', 'permutaciones', 'sello']: globals()[f]()
