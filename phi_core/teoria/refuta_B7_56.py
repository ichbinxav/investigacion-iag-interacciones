"""56: T3 exhaustivo k=2,3 (clausura por pares frente a la condicion), T2 por cuenta exacta, y C1 en |Y|=3 con 2 y 3 padres."""
import itertools, random, functools
print = functools.partial(print, flush=True)
bins = [{(0,0):0,(1,1):1,(0,1):a,(1,0):b} for a in (0,1) for b in (0,1)]
def clausura(gen, ops, tope=10**6):
    S = set(gen); nue = list(S)
    while nue:
        otro = []
        for a in nue:
            for b in list(S):
                for o in ops:
                    for u, v in ((a, b), (b, a)):
                        c = tuple(o[p] for p in zip(u, v))
                        if c not in S: S.add(c); otro.append(c)
        nue = otro
        if len(S) > tope: break
    return S
for k in (2, 3):
    X = list(itertools.product((0, 1), repeat=k)); mal = casos = 0; full = clausura([tuple(x[i] for x in X) for i in range(k)], bins); print('k', k, 'alcanzadas', len(full), 'de', 2**(2**k - 2))
    for r in range(1, len(X) + 1):
        for D in itertools.combinations(range(len(X)), r):
            res = {tuple(t[i] for i in D) for t in full}
            for f in itertools.product((0, 1), repeat=r):
                P = [X[i] for i, y in zip(D, f) if y]; N = [X[i] for i, y in zip(D, f) if not y]
                cond = not any(all(a <= b for a, b in zip(u, w)) for u in P for w in N) and (0,)*k not in P and (1,)*k not in N
                casos += 1; mal += cond != (f in res)
    print('  T3(b) sobre todo subconjunto de datos: casos', casos, 'fallos', mal)
for m, c in ((10, 10), (50, 50), (200, 100)): print('T2 celdas', c, 'datos', m, 'error exacto con masa 1/m: %.4f cota %.4f' % (c / m * (1 - 1/m)**m, c / 2.718281828 / m))
# C1: |Y|=3. Vectores con las 3 coordenadas distintas: se alcanza cualquier eleccion a la vez que un comportamiento dado en los subcubos?
Pm = list(itertools.permutations(range(3))); pares = [(a, b) for a in range(3) for b in range(3) if a != b]
ops3 = [{**{(i, i): i for i in range(3)}, **dict(zip(pares, e))} for e in itertools.product(*pares)]
ops3 = random.Random(0).sample(ops3, 12)   # 12 de las 64: lo alcanzado es cota inferior
C = clausura([tuple(p[i] for p in Pm) for i in range(3)], ops3); print('C1, solo en las 6 permutaciones: alcanzadas', len(C), 'de', 3**6)
