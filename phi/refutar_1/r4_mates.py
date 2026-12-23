"""Refutacion de matematicas con programas propios. Partes: 761 | semillas | sufijo | bic | reparar | seguro | cotas"""
import numpy as np, itertools, math, random, sys, statistics as st
from numba import njit
from time import perf_counter as T
np.seterr(all='ignore'); parte = sys.argv[1]
def familia(expo, q=5, nv=3):
    X = np.array(list(itertools.product(range(q), repeat=nv))); M = np.array([[math.prod(int(v)**e for v, e in zip(x, m)) % q for x in X] for m in expo])
    L = [np.zeros(len(X), int)]
    for i in range(len(expo)): L += [a*M[i] % q for a in range(1, q)]
    for i, j in itertools.combinations(range(len(expo)), 2): L += [(a*M[i]+b*M[j]) % q for a in range(1, q) for b in range(1, q)]
    return X, M, np.array(L)
G2 = [e for e in itertools.product(range(3), repeat=3) if sum(e) <= 2]
def arbol(H, ids, q=5):
    """voraz por pares separados; devuelve nodo=(pregunta, {respuesta: nodo}) u hoja"""
    if len(ids) == 1: return int(ids[0])
    s = sum((H[ids] == y).sum(0)**2 for y in range(q)); k = int(s.argmin()); return (k, {y: arbol(H, ids[H[ids, k] == y]) for y in range(q) if (H[ids, k] == y).any()})
def baja(t, f):
    c = []
    while isinstance(t, tuple):
        c.append(t[0]); t = t[1].get(int(f[t[0]]))
        if t is None: return None, c
    return t, c
if parte == '761':
    X, M, H = familia(G2); print('leyes', len(H), 'funciones distintas', len({tuple(h) for h in H})); A = arbol(H, np.arange(761))
    p = np.array([len(baja(A, h)[1]) for h in H]); print('arbol voraz: media', p.mean(), 'max', p.max(), dict(zip(*np.unique(p, return_counts=True))))
    Q = [(2, 1, 1), (2, 0, 2), (1, 3, 2), (0, 3, 4), (1, 2, 1)]; i5 = [int(np.flatnonzero((X == q).all(1))[0]) for q in Q]; print('las 5 preguntas fijas del revisor separan', len({tuple(h[i5]) for h in H}), 'de 761')
    r = np.random.default_rng(3); ok = {m: np.mean([len(np.unique(H[:, r.choice(125, m, replace=False)], axis=0)) == 761 for _ in range(1500)]) for m in (5, 6, 7, 8, 10)}; print('conjuntos fijos AL AZAR que separan las 761:', ok)
    dentro = {tuple(h) for h in H}; ac = n = 0; pas = np.zeros(6)
    while n < 3000:
        f = (r.integers(1, 5, 3)@M[r.choice(10, 3, replace=False)]) % 5
        if tuple(f) in dentro: continue
        n += 1; h, c = baja(A, f)
        if h is None: continue
        ac += 1; l = np.setdiff1d(np.arange(125), c); e = (H[h] != f)[l].sum()
        for v in range(6): pas[v] += math.comb(len(l)-int(e), v)/math.comb(len(l), v)
    print('leyes de 3 terminos (fuera): el arbol da una ley falsa', ac/n, 'tras 1..5 comprobaciones', (pas/n)[1:].round(4))
    # el mismo control aplicado DENTRO: coste de fiarse
    print('coste total con 3 comprobaciones siempre:', p.mean()+3, ' con 5:', p.mean()+5, ' (435 -> ', 435+300, 'o', 435+500, 'por 100 leyes)')
if parte == 'semillas':
    # ¿salen 435 y 3.020 a la vez con una semilla natural? varias ordenaciones de monomios y formas de sortear
    ords = {'producto': G2, 'grado': sorted(G2, key=lambda e: (sum(e), e)), 'grado inverso': sorted(G2, key=lambda e: (sum(e), tuple(-x for x in e))), 'cte,lin,cuad,cruz': [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (2, 0, 0), (0, 2, 0), (0, 0, 2), (1, 1, 0), (1, 0, 1), (0, 1, 1)]}
    tot = ac = 0
    for nom, ex in ords.items():
        X, M, H = familia(ex); A = arbol(H, np.arange(761)); pv = np.array([len(baja(A, h)[1]) for h in H]); gr = np.zeros(761, int); viv = np.ones(761, bool); ps = np.zeros(761, int)
        for k in range(125):
            ps[viv] += 1; _, iv, cn = np.unique(gr*5+H[:, k], return_inverse=True, return_counts=True); gr = iv; viv = cn[iv] > 1
        for s in list(range(0, 154))+[2026]:
            R = {'np integers': np.random.default_rng(s).integers(761, size=100), 'np integers(0,761)+legacy': np.random.RandomState(s).randint(0, 761, 100), 'np choice sin repetir': np.random.default_rng(s).choice(761, 100, replace=False)}
            r = random.Random(s); R['randrange'] = np.array([r.randrange(761) for _ in range(100)]); r = random.Random(s); R['sample'] = np.array(r.sample(range(761), 100))
            for k, ix in R.items():
                tot += 1; a, b = int(pv[ix].sum()), int(ps[ix].sum())
                if b == 3020 or (a == 435 and abs(b-3020) < 6): print('  ', nom, k, 'semilla', s, 'voraz', a, 'en orden', b, '<<< LAS DOS' if (a, b) == (435, 3020) else '')
                ac += (a, b) == (435, 3020)
    print('probadas', tot, 'aciertos dobles', ac)
if parte == 'sufijo':
    r = np.random.default_rng(0); m = 16
    for N in (4000, 64000):
        x, y = r.integers(0, m, (2, N)); w = r.integers(-50, 50, N); lim = np.arange(m)[:, None]
        def suf(): return np.bincount(x*m+y, weights=w, minlength=m*m).reshape(m, m)[::-1, ::-1].cumsum(0).cumsum(1)[::-1, ::-1]
        def mat_int(): return ((x >= lim)*w)@(y >= lim).T                              # el 'mejor rival directo' del revisor: enteros, sin BLAS
        def mat_f64(): return ((x >= lim)*w.astype(np.float64))@(y >= lim).T.astype(np.float64)
        def mat_f32(): return ((x >= lim)*w.astype(np.float32))@(y >= lim).T.astype(np.float32)
        def celdas():                                                                   # agrupar en celdas y sumar cada umbral a lo bruto: O(N + K*m*m)
            g = np.bincount(x*m+y, weights=w, minlength=m*m).reshape(m, m); U = np.triu(np.ones((m, m))); return U@g@U.T
        F = {'sufijo': suf, 'matrices enteras (rival del revisor)': mat_int, 'matrices float64 (BLAS)': mat_f64, 'matrices float32 (BLAS)': mat_f32, 'celdas + dos productos 16x16': celdas}; R = {k: [] for k in F}; ref = suf()
        for _ in range(41):
            for k in random.sample(list(F), len(F)):
                t = T(); z = F[k](); R[k].append(T()-t); assert np.abs(z-ref).max() < .5
        s = st.median(R['sufijo']); print('N', N, {k: (round(1e3*st.median(v), 4), f'{st.median(v)/s:.1f}x') for k, v in R.items()})
if parte == 'bic':
    r = np.random.default_rng(1); ok = {}; n = 60
    for ruido in (0., 1e-6, 1e-2):
        c = dict(crudo=0, suelo_relativo=0, suelo_fijo_1e28=0)
        for _ in range(300):
            x = r.uniform(-1, 1, (n, 1)); B = np.hstack([x**k for k in range(6)]); S = sorted(r.choice(6, 2, replace=False)); y = B[:, S]@(r.choice([-1, 1], 2)*r.uniform(.5, 2, 2))+ruido*r.normal(size=n); m = {}
            for k in range(1, 5):
                for J in itertools.combinations(range(6), k): w = np.linalg.lstsq(B[:, J], y, rcond=None)[0]; m[J] = float(np.mean((B[:, J]@w-y)**2))
            for nom, f in (('crudo', lambda v: math.log(v) if v > 0 else -1e9), ('suelo_relativo', lambda v: math.log(max(v, 1e-24*np.mean(y*y)))), ('suelo_fijo_1e28', lambda v: math.log(max(v, 1e-28)))):
                c[nom] += list(min(m, key=lambda J: n*f(m[J])+len(J)*math.log(n))) == [int(z) for z in S]
        print('ruido', ruido, 'aciertos de 300:', c)
if parte == 'reparar':
    par = lambda v: v.bit_count() & 1; r = random.Random(4); n = 64; col = [c for c in range(128) if par(c)]; assert len(col) == 64; Qs = [sum((col[j] >> i & 1) << j for j in range(n)) for i in range(7)]; donde = {c: j for j, c in enumerate(col)}
    for k in (0, 1, 2, 3, 4, 5):
        e = a = 0; N = 6000
        for _ in range(N):
            d = 0
            for j in r.sample(range(n), k): d ^= 1 << j
            s = sum(par(d & q) << i for i, q in enumerate(Qs)); g = 0 if s == 0 else 1 << donde[s] if s in donde else None
            if g is None: a += 1; continue
            if any(par((d ^ g) & r.getrandbits(n)) for _ in range(5)): a += 1; continue
            e += g != d
        print('cambios', k, 'error', e/N, 'reaprende', a/N, 'coste medio', 12+(64-12)*a/N if k > 1 else 12)
if parte == 'seguro':
    b, ev, pr = 71945, 101783, 89749; print('PHI-71..73: evolucionado', f'{ev/b-1:+.2%}', 'protegido', f'{pr/b-1:+.2%}', '| el seguro ahorra frente a usar solo el evolucionado', ev-pr, f'({1-pr/ev:.1%})', 'y evita', f'{(ev-pr)/(ev-b):.0%}', 'de la perdida')
    b, pr, co = 78408, 97977, 86289; print('PHI-74..76: protegido', f'{pr/b-1:+.2%}', 'compartido', f'{co/b-1:+.2%}', 'tiempo', f'{122.18/97.15-1:+.1%} {133.97/97.15-1:+.1%}')
    print('para ganar una carrera 4:1 el experimento tiene que ser mas de 4 veces mas rapido que la base: no ganar NO significa ser siempre peor')
    print('PHI-41/42: 1-903/1347 =', 1-903/1347, '| PHI-51:', 1-587188/1104953, 1-377.53/405.08, '| PHI-68:', 71744/29672-1, '| 1.809/0.0109 =', 1.809/.0109, '| PHI-95 812->579', 1-579/812, '684->579', 1-579/684)
if parte == 'cotas':
    # BIC aparte: cota de rango frente a filas, y proyeccion por el lado contrario, en GL(4,2)
    n = 4; O = [(i, j) for i in range(n) for j in range(n) if i != j]; I = (1, 2, 4, 8); d = {I: 0}; q = [I]
    for a in q:
        for i, j in O:
            b = a[:i]+(a[i]^a[j],)+a[i+1:]
            if b not in d: d[b] = d[a]+1; q.append(b)
    def rk(a):
        a = list(a); k = 0
        while a:
            p = a.pop()
            if p: k += 1; l = p & -p; a = [x ^ p if x & l else x for x in a]
        return k
    rr = [(rk([x ^ y for x, y in zip(a, I)]), sum(x != y for x, y in zip(a, I)), d[a]) for a in q]; z = np.array(rr)
    print('rango de una puerta E:', rk(q[1]), ' rango de E-I:', rr[1][0], '| rango<=filas siempre:', bool((z[:, 0] <= z[:, 1]).all()), '| filas<=distancia:', bool((z[:, 1] <= z[:, 2]).all()), '| medias', z.mean(0))
    print('indistinguibilidad con un solo valor de llegada: 0 consultas; con 2, n consultas (argumento directo)')
