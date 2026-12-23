"""Refutador 3, resultado 11. (a) teoremas 2 y 4 con programa propio y el contraejemplo cruzado; (b) rivales mejores que el arbol de parejas sin freno."""
import sys, os, math, itertools as it, numpy as np, random
A = os.path.dirname(os.path.abspath(__file__))
def G(S, F, c, r, d):
    k = lambda v: sum(x is not None for x in v); bajo = lambda u, v: u != v and all(a is None or a == b for a, b in zip(u, v))
    return sum(max([0] + [c * k(u) - r for u in S if bajo(u, x)]) for x in [*S, *F]) - sum(c * k(v) + d for v in S)
def piezas(F):
    C = set(F)
    while True:
        N = {tuple(x if x == y else None for x, y in zip(a, b)) for a, b in it.combinations(C, 2)} - C
        if not N: return [v for v in C - set(F) if any(x is not None for x in v)]
        C |= N
if sys.argv[1] == 'teo':
    F = [(0,0,0,0),(0,0,0,1),(0,0,1,0),(1,1,0,0),(1,1,1,1)]; P = piezas(F); T = {frozenset(S): G(S, F, 4, 1, 1) for q in range(len(P)+1) for S in it.combinations(P, q)}
    B = [(sorted(map(str, S)), g, max(h for R, h in T.items() if R >= S)) for S, g in T.items() if all(T[S | {v}] <= g for v in P if v not in S) and max(h for R, h in T.items() if R >= S) > g]; print('contraejemplo cruzado: conjuntos atascados', len(B), B[:1], flush=True)
    R = random.Random(33); n = mal = 0; ct = [0]
    while n < 300:
        p = 7; F = set()
        def baja(pre, o):
            if not o: F.add(tuple(pre)); return
            k = R.randint(1, len(o))
            for h in range(R.randint(1, 3)):
                f = list(pre)
                for i in o[:k]: ct[0] += 1; f[i] = ct[0]      # valores nuevos: familias anidadas seguras
                baja(f, o[k:])
        o = list(range(p)); R.shuffle(o); baja([0]*p, o[R.randint(0, 4):]); F = list(F)
        if not 2 < len(F) <= 20: continue
        P = piezas(F)
        if not 2 <= len(P) <= 9: continue
        le = lambda u, v: all(a is None or a == b for a, b in zip(u, v))
        if any(le(u, f) and le(v, f) and not le(u, v) and not le(v, u) for f in F for u, v in it.combinations(P, 2)): continue
        c, r, d = 4, R.choice((1, 3, 6, 9)), R.choice((0, 1, 5)); P = [v for v in P if c * sum(x is not None for x in v) > r]
        if len(P) < 2: continue
        n += 1
        for _ in range(12):
            u, v = R.sample(P, 2); S = [x for x in P if x not in (u, v) and R.random() < .5]; mal += G(S+[u,v],F,c,r,d) - G(S+[u],F,c,r,d) > G(S+[v],F,c,r,d) - G(S,F,c,r,d)
    print('pisos menguantes, 3600 pruebas anidadas: fallos', mal)
else:
    import importlib.util; s = importlib.util.spec_from_file_location('x', os.path.join(A, '11_experimento.py')); X = importlib.util.module_from_spec(s); s.loader.exec_module(X); p, a = X.p, X.A
    def grupos(H, x, r, al=1., be=.15, pas=12):
        "rival clasico: grupos de leyes (mezcla de Dirichlet, muestreo de Gibbs); cada grupo aprende que casillas son fijas y cuales libres"
        H = np.array(H); n = len(H); z = np.zeros(n, int); K = n + 1; C = np.zeros((K, p, a)); m = np.zeros(K); J = np.arange(p); ac = 0; tot = 0.
        for i in range(n): C[0, J, H[i]] += 1; m[0] += 1
        def pr(y):
            w = m.copy(); w[np.argmin(m)] = al if m.min() == 0 else m.min()
            return w * ((C[:, J, y] + be) / (m[:, None] + a * be)).prod(1) * ((m > 0) | (np.arange(K) == np.argmin(m)))
        for q in range(pas):
            for i in range(n):
                k = z[i]; C[k, J, H[i]] -= 1; m[k] -= 1; w = pr(H[i]); k = r.choice(K, p=w / w.sum()); z[i] = k; C[k, J, H[i]] += 1; m[k] += 1
            if q >= pas // 2: tot += pr(x).sum() / (n + al); ac += 1
        return -math.log2(tot / ac)
    t, sem, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = np.random.default_rng([11, sem]); D = []
    for w_ in range(W):
        S = X.mundo(t, R); r = np.random.default_rng([311, w_]); al = {k: .5 for k in range(p + 1)}; B = np.zeros((4, X.T)); L = np.zeros(3)
        for i, x in enumerate(S):
            H = S[:i]; q = X.columnas(H); un = p * math.log2(a); co = -sum(math.log2(q[j, x[j]]) for j in range(p)); cl = X.chowliu(H, x) if i > 1 else co; gr = grupos(H, x, r) if i > 1 else co
            o = X.niveles(H, X.cierre(H, 1), q, al)(x); Z = sum(o.values())
            for k in o: al[k] += o[k] / Z
            v = np.array([un, co, cl]); ww = 2. ** (-(L - L.min())); mz = -math.log2((ww / ww.sum() * 2. ** -v).sum()); L += v
            B[:, i] = -math.log2(Z), cl, mz, gr
        D.append(B)
    D = np.array(D)[:, :, 1:].mean(2); print(t, W, 'mundos; bits por ley desde la 2a: piezas', D[:,0].mean().round(2), '| parejas', D[:,1].mean().round(2), '| parejas con freno', D[:,2].mean().round(2), '| grupos', D[:,3].mean().round(2))
    for j, nm in ((1, 'parejas'), (2, 'parejas con freno'), (3, 'grupos')): d = D[:, j] - D[:, 0]; print(f'   piezas gana a {nm}: {d.mean():.2f} ± {d.std(ddof=1)/W**.5:.2f} bits, en {(d>0).sum()} de {W}', flush=True)
