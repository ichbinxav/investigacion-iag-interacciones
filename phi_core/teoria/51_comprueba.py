"""Comprueba 51.md. Precio de una propiedad = menor numero de puntos S tal que toda ley de H nula en S cae en V.
Uso: precio | rango | azar"""
import sys, itertools as it, random, math
from fractions import Fraction
P = 1000003
def rango(M):
    M = [r[:] for r in M]; r = 0
    for c in range(len(M[0]) if M else 0):
        k = next((i for i in range(r, len(M)) if M[i][c] % P), None)
        if k is None: continue
        M[r], M[k] = M[k], M[r]; q = pow(M[r][c], P - 2, P); M[r] = [x * q % P for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] % P: q = M[i][c]; M[i] = [(x - q * y) % P for x, y in zip(M[i], M[r])]
        r += 1
    return r
def precio(X, base, ecuaciones):
    """X puntos, base de H, ecuaciones = pares (p,q) con f(p)=f(q) que definen V. S sirve si V^perp cae en el espacio de las evaluaciones en S.
    Recorre TODOS los subconjuntos por tamano."""
    ev = {p: [b(p) % P for b in base] for p in X}; E = [[(a - b) % P for a, b in zip(ev[p], ev[q])] for p, q in ecuaciones]
    cod = rango(E); D = rango(list(ev.values()))
    for m in range(cod, D + 1):
        for S in it.combinations(X, m):
            F = [ev[p] for p in S]
            if rango(F + E) == rango(F): return m, cod, D
def mono(e): return lambda p: math.prod(x ** k for x, k in zip(p, e))
def cambia(p, i, v): return p[:i] + (v,) + p[i + 1:]
def main_precio():
    print('mundo; propiedad; precio exacto (busqueda total); 2*dimA o dimH segun teorema; codim; dim H')
    for n in (2, 3, 4):
        X = list(it.product((0, 1), repeat=n))
        for k in range(1, n + 1):
            B = [mono(e) for e in X if sum(e) <= k]
            if n == 4 and k > 2: continue  # demasiados subconjuntos
            r = precio(X, B, [(p, cambia(p, 0, 1 - p[0])) for p in X]); t = 2 * sum(math.comb(n - 1, j) for j in range(k)); print(f'bits n={n} k={k}; x0 no influye;', r[0], t, r[1], r[2], 'OK' if r[0] == t else 'FALLO', flush=True)
            r = precio(X, B, [(p, (p[1], p[0]) + p[2:]) for p in X]); t = 2 * sum(math.comb(n - 2, j) for j in range(k)); print(f'bits n={n} k={k}; x0,x1 intercambiables;', r[0], t, r[1], r[2], 'OK' if r[0] == t else 'FALLO', flush=True)
    for d, L in ((1, 3), (2, 4)):
        X = list(it.product(range(L), repeat=2)); B = [mono(e) for e in it.product(range(d + 1), repeat=2)]
        r = precio(X, B, [((x, y), (y, x)) for x, y in X]); print(f'polinomios grado<={d} por variable, rejilla {L}x{L}; f(x,y)=f(y,x);', r[0], d * (d + 1), r[1], r[2], 'OK' if r[0] == d * (d + 1) else 'FALLO', flush=True)
        r = precio(X, B, [((x, y), (0, y)) for x, y in X]); print(f'polinomios grado<={d}, rejilla {L}x{L}; x no influye;', r[0], (d + 1) ** 2, r[1], r[2], 'OK' if r[0] == (d + 1) ** 2 else 'FALLO', flush=True)
def main_rango():
    print('salidas SOLO 0/1 y la maquina lo sabe: el precio depende de la ley. n, k, propiedad, leyes con la propiedad, {precio: cuantas}, teorema sin acotar')
    for n, k in ((2, 1), (2, 2), (3, 1), (3, 2), (3, 3), (4, 1), (4, 2)):
        X = list(it.product((0, 1), repeat=n)); N = len(X); H = []
        sub = [[j for j in range(N) if all(a <= b for a, b in zip(X[j], X[i]))] for i in range(N)]
        for v in range(1 << N):
            ok = True
            for i in range(N):
                if sum(X[i]) > k and sum((-1) ** (sum(X[i]) - sum(X[j])) * (v >> j & 1) for j in sub[i]): ok = False; break
            if ok: H.append(v)
        idx = {p: i for i, p in enumerate(X)}; par = [(idx[p], idx[cambia(p, 0, 1)]) for p in X if p[0] == 0]
        for nom, pr in (('no influye', lambda v: all((v >> a & 1) == (v >> b & 1) for a, b in par)), ('nunca baja', lambda v: all((v >> a & 1) <= (v >> b & 1) for a, b in par))):
            si = [v for v in H if pr(v)]; no = [v for v in H if not pr(v)]; T = {}
            for f in si:
                dif = {f ^ g for g in no}
                for m in range(N + 1):
                    if any(all(d & S for d in dif) for S in (sum(1 << i for i in c) for c in it.combinations(range(N), m))): break
                T[m] = T.get(m, 0) + 1
            print(n, k, nom, len(si), 'de', len(H), dict(sorted(T.items())), 2 * sum(math.comb(n - 1, j) for j in range(k)), flush=True)
def main_azar():
    r = random.Random(51); n, k = 30, 3; pares = 48; print('n=30, k=3. pares al azar por examen:', pares, ' observaciones', 2 * pares)
    print('certificado seguro', 2 * sum(math.comb(n - 1, j) for j in range(k)), ' identidad', sum(math.comb(n, j) for j in range(k + 1)))
    def examen(b, viola): return any(viola(b([r.getrandbits(1) for _ in range(n - 1)])) for _ in range(pares))
    V = 3000
    print('influye solo si x1=x2=1 (peor caso): detectado', sum(examen(lambda x: x[0] * x[1], lambda y: y != 0) for _ in range(V)), 'de', V)
    c = 0
    for _ in range(V):
        t = [(r.randrange(n - 1), r.randrange(n - 1), r.choice((-2, -1, 1, 2))) for _ in range(r.randint(1, 8))]
        z = {}
        for i, j, a in t: q = (min(i, j), max(i, j)); z[q] = z.get(q, 0) + a
        if not any(z.values()): c += 1; continue
        c += examen(lambda x: sum(a * x[i] * x[j] for (i, j), a in z.items()), lambda y: y != 0)
    print('influencias al azar de orden 2: detectadas', c, 'de', V, '(cuenta como acierto las que se anulan)')
    print('estorba en un solo caso, 2*(numero de unos)-1: detectado', sum(examen(lambda x: 2 * sum(x) - 1, lambda y: y < 0) for _ in range(V)), 'de', V)
    # certificado determinista: bola de radio k-1
    for n2, k2 in ((6, 2), (6, 3), (8, 3)):
        X = [p for p in it.product((0, 1), repeat=n2 - 1)]; B = [mono(e) for e in X if sum(e) < k2]; T = [p for p in X if sum(p) < k2]
        print('bola determina la influencia', n2, k2, rango([[b(p) for b in B] for p in T]) == len(B), 2 * len(T))
globals()['main_' + sys.argv[1]]()
