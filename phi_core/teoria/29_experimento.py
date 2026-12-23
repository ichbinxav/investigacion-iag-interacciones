"Mundos nuevos de estado visible: aprender una tabla por mando frente a compartir entre mandos gemelos (por cosa)."
import random, collections
def mundo(sem, n, K, g):
    r = random.Random(sem); P = [r.sample(range(n), 3) for _ in range(n)]; T = [[r.randrange(2) for _ in range(8)] for _ in range(n)]
    W = [{j: (r.randrange(n), r.randrange(2), r.randrange(2)) for j in r.sample(range(n), g)} for _ in range(K)]
    def tic(x): return tuple(T[j][4 * x[P[j][0]] + 2 * x[P[j][1]] + x[P[j][2]]] for j in range(n))
    def paso(x, a):
        y = tic(x); z = list(y)
        for j, (l, c, q) in W[a].items(): z[j] = y[l] ^ c if q else c
        return tuple(z)
    return tic, paso
def aprende(D, n, K, r, minimo=3):
    "junta (a,b) en v si coincidieron siempre y en >= minimo estados; voto por clase; tic = clase de tamano >= K-r si es unica"
    out = []
    for v in range(n):
        T = [{} for _ in range(K)]
        for (x, a), z in D.items(): T[a][x] = z[v]
        ig = lambda a, b: (lambda c: len(c) >= minimo and all(T[a][x] == T[b][x] for x in c))(T[a].keys() & T[b].keys())
        G = []
        for a in sorted(range(K), key=lambda a: -len(T[a])):
            for g in G:
                if all(ig(a, b) for b in g): g.append(a); break
            else: G.append([a])
        U = [{x: y for a in g for x, y in T[a].items()} for g in G]; cand = [i for i, g in enumerate(G) if len(g) >= K - r]
        out.append((T, G, U, cand[0] if len(cand) == 1 else None))
    return out
def voto(T, x, b):
    "control: mayoria de todos los mandos vistos en x, sin mirar quien es gemelo de quien"
    c = collections.Counter(t[x] for t in T if x in t); return b if not c or c[0] == c[1] else c.most_common(1)[0][0]
n, K = 6, 7; X = [tuple(i >> j & 1 for j in range(n)) for i in range(2 ** n)]
for g in (1, 2, 4):
    for N in (60, 120, 240, 400):
        s = collections.Counter(); t0 = 0
        for sem in range(40):
            tic, paso = mundo(sem + 1000 * g, n, K, g); r = random.Random(sem); pares = [(x, a) for x in X for a in range(K)]; D = {p: paso(*p) for p in r.sample(pares, N)}
            L = aprende(D, n, K, 3); base = [collections.Counter(z[v] for z in D.values()).most_common(1)[0][0] for v in range(n)]
            for x, a in pares:
                if (x, a) in D: continue
                z = paso(x, a)
                for v in range(n):
                    T, G, U, c = L[v]; i = next(i for i, q in enumerate(G) if a in q); s['n'] += 1; s['tabla'] += base[v] == z[v]; s['voto'] += voto(L[v][0], x, base[v]) == z[v]; s['gemelos'] += U[i].get(x, base[v]) == z[v]
            for x in X:
                y = tic(x)
                for v in range(n):
                    T, G, U, c = L[v]; s['m'] += 1; s['votot'] += voto(T, x, base[v]) == y[v]; s['azar'] += T[r.randrange(K)].get(x, base[v]) == y[v]
                    if c is not None and x in U[c]: s['dice'] += 1; s['bien'] += U[c][x] == y[v]
        q = max(1, s['n'])
        print(f"escribe {g} de {n}, obs {N}/448: no vistos: tabla {s['tabla']/q:.3f} voto {s['voto']/q:.3f} gemelos {s['gemelos']/q:.3f} | 'y si no toco' (nunca visto): responde {s['dice']/s['m']:.3f}, acierta {s['bien']/max(1,s['dice']):.3f}; voto {s['votot']/s['m']:.3f}, mando al azar {s['azar']/s['m']:.3f}")
