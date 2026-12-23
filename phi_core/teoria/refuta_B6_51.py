"""Refuta 51: precios en casos que el autor no hizo (basta que ningun conjunto de tamano precio-1 certifique) y rival: busqueda por mitades."""
import itertools as it, math, random, os, sys
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '51_comprueba.py')).read().rsplit('globals()', 1)[0]; exec(s)
def prueba(nom, X, B, E, t, tope=9000):
    ev = {p: [b(p) % P for b in B] for p in X}; F = [[(a-b) % P for a, b in zip(ev[p], ev[q])] for p, q in E]; r = random.Random(1)
    ok = lambda S: rango([ev[p] for p in S]+F) == rango([ev[p] for p in S])
    n = math.comb(len(X), t-1); C = it.combinations(X, t-1) if n <= tope else (r.sample(X, t-1) for _ in range(400))
    print(nom, 'precio', t, '| conjuntos de t-1', n if n <= tope else '400 al azar', '| alguno certifica:', any(map(ok, C)), flush=True)
    return ok
for n, k in ((4, 3), (4, 4), (5, 2)):
    X = list(it.product((0, 1), repeat=n)); B = [mono(e) for e in X if sum(e) <= k]; t = 2*sum(math.comb(n-1, j) for j in range(k))
    ok = prueba(f'bits {n},{k} no influye', X, B, [(p, cambia(p, 0, 1-p[0])) for p in X], t)
    print('   la bola certifica:', ok([p for p in X if sum(p[1:]) < k]))
def exam(f, n, k, d, r):
    "variables relevantes: parejas al azar iguales en lo ya hallado; si difieren, busqueda por mitades"
    V = []; c = 0; seg = 0; M = math.ceil(2**k*math.log(8/d))
    while seg < M:
        u = [r.getrandbits(1) for _ in range(n)]; v = [u[i] if i in V else r.getrandbits(1) for i in range(n)]; a, b = f(u), f(v); c += 2
        if a == b: seg += 1; continue
        D = [i for i in range(n) if u[i] != v[i]]
        while len(D) > 1:
            h = D[:len(D)//2]; w = u[:]
            for i in h: w[i] = v[i]
            x = f(w); c += 1
            if x != a: v = w; b = x; D = h
            else: u = w; a = x; D = D[len(D)//2:]
        V.append(D[0]); seg = 0
    return set(V), c
r = random.Random(2)
for k in (2, 3):
    cs = []; mal = 0
    for _ in range(400):
        R = r.sample(range(30), 5); G = [(tuple(r.sample(R, k)), r.choice((-2, -1, 1, 2, 3))) for _ in range(3)]; Z = {}
        for S, a in G: Z[tuple(sorted(S))] = Z.get(tuple(sorted(S)), 0)+a
        rel = {i for S, a in Z.items() if a for i in S}; V, c = exam(lambda u: sum(a for S, a in Z.items() if all(u[i] for i in S)), 30, k, .05, r); cs.append(c); mal += V != rel
    m = math.ceil(2**(k-1)*math.log(30/.05)); print(f'k={k}: por mitades, media {sum(cs)/400:.0f} observaciones, peor {max(cs)}, fallos {mal}/400 | mando a mando (51): {60*m}')
