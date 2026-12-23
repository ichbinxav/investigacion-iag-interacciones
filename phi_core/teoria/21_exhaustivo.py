"""21. Comprueba el teorema de la prima contra un juego resuelto por fuerza bruta, y la reduccion de NP-dureza.
 uso: 21_exhaustivo.py tres | cuatro SEMILLA SEGUNDOS | grafos
Mundo: estados 0..n-1, el ultimo es la meta (absorbente). Ley f: tupla de llegadas, pareja q=(s,u) en la casilla s*b+u.
Mentira: una casilla donde el mundo llega a otro sitio. A lo mas k mentiras. Comprobar una casilla cuesta 1 y dice su llegada de verdad."""
import sys, time, itertools, random
from functools import lru_cache
def llega(w, b, G, s, veta=None):
    v = {s}; P = [s]
    while P:
        x = P.pop()
        if x == G: return True
        for u in range(b):
            y = w[x * b + u]
            if y not in v: v.add(y); P.append(y)
    return False
def mundos(f, k, n):
    "todos los conjuntos de 1..k mentiras"
    for j in range(1, k + 1):
        for C in itertools.combinations(range(len(f)), j):
            for V in itertools.product(*[[x for x in range(n) if x != f[c]] for c in C]): yield dict(zip(C, V))
def formula(f, b, n, k, s0=0):
    """la cuenta del teorema: menor Q tal que hay un paseo por f de s0 a la meta en el que ningun paso puede ser la primera mentira de un mundo malo que Q no toque"""
    G = n - 1; malos = {}                              # casilla -> conjuntos de casillas de los mundos en que mentir ahi es mortal
    for D in mundos(f, k, n):
        w = list(f)
        for c, x in D.items(): w[c] = x
        if not llega(w, b, G, s0): continue
        for c, x in D.items():
            if not llega(w, b, G, x): malos.setdefault(c, set()).add(frozenset(D))
    for m in range(len(f) + 1):
        for Q in itertools.combinations(range(len(f)), m):
            ini = (s0, frozenset(Q)); v = {ini}; P = [ini]
            while P:
                s, K = P.pop()
                if s == G: return m
                for u in range(b):
                    c = s * b + u
                    if c not in K and any(not (D & K) for D in malos.get(c, ())): continue
                    e = (f[c], K | {c})
                    if e not in v: v.add(e); P.append(e)
    return None
def bruto(f, b, n, k, s0=0):
    "el juego entero, sin usar el teorema: que se puede garantizar y cuantas comprobaciones se pagan si f es verdad"
    G = n - 1; N = len(f)
    @lru_cache(None)
    def gana(K):
        "posiciones desde las que se garantiza (llegar siempre que en el mundo de verdad se pudiera llegar desde s0)"
        libres = [c for c in range(N) if K[c] is None]; q = k - sum(1 for c in range(N) if K[c] is not None and K[c] != f[c])
        def resp(c): return range(n) if q > 0 else (f[c],)
        if not libres: return frozenset(range(n)) if not llega(K, b, G, s0) else frozenset(p for p in range(n) if llega(K, b, G, p))
        W = {G}
        hijos = {c: [(x, gana(K[:c] + (x,) + K[c + 1:])) for x in resp(c)] for c in libres}
        for p in range(n):
            if any(all(p in g for _, g in H) for H in hijos.values()): W.add(p)
        for c, H in hijos.items():
            if all(x in g for x, g in H): W.add(c // b)
        while True:
            m = [p for p in range(G) if p not in W and any(K[p * b + u] in W for u in range(b) if K[p * b + u] is not None)]
            if not m: return frozenset(W)
            W.update(m)
    @lru_cache(None)
    def coste(K):
        "coste de cada posicion en la rama en que todo lo visto da la razon a f"
        C = [99] * n; C[G] = 0; libres = [c for c in range(N) if K[c] is None]
        for c in libres:
            S = coste(K[:c] + (f[c],) + K[c + 1:]); M = [(x, gana(K[:c] + (x,) + K[c + 1:])) for x in range(n) if x != f[c]] if k else []
            for p in range(G):
                if all(p in g for _, g in M): C[p] = min(C[p], 1 + S[p])
            if all(x in g for x, g in M): C[c // b] = min(C[c // b], S[f[c]])
        for _ in range(n):
            for p in range(G):
                for u in range(b):
                    if K[p * b + u] is not None: C[p] = min(C[p], C[K[p * b + u]])
        return tuple(C)
    return coste((None,) * N)[s0]
def tres():
    for k in (1, 2, 3, 4):
        t = mal = 0; h = {}
        for f in itertools.product(range(3), repeat=4):
            if not llega(f, 2, 2, 0): continue
            a, c = formula(f, 2, 3, k), bruto(f, 2, 3, k); t += 1; mal += a != c; h[a] = h.get(a, 0) + 1
        print(f'3 estados, 2 entradas, k={k}: {t} leyes, {mal} fallos, reparto de la prima {dict(sorted(h.items()))}')
def cuatro(sem, seg):
    r = random.Random(sem); fin = time.time() + seg; t = mal = 0; h = {}
    while time.time() < fin:
        f = tuple(r.randrange(4) for _ in range(6)); k = r.choice((1, 2, 2, 3))
        if not llega(f, 2, 3, 0): continue
        a, c = formula(f, 2, 4, k), bruto(f, 2, 4, k); t += 1; mal += a != c; h[(k, a)] = h.get((k, a), 0) + 1
    print(f'4 estados, 2 entradas, al azar (semilla {sem}): {t} leyes, {mal} fallos, (k, prima): {dict(sorted(h.items()))}')
def reduccion(m, A):
    "mundo de la prueba de NP-dureza. Devuelve (transiciones {(s,u):llegada}, posibles mentiras {(s,u):[llegadas]}, s0, meta)"
    T = {}; L = {}; G = 'meta'; cad = [f'c{h}_0' for h in (0, 1)]
    for h in (0, 1):
        for i in range(m + 1): T[f'c{h}_{i}', 'a'] = f'c{h}_{i+1}' if i < m else G; L[f'c{h}_{i}', 'a'] = ['muerto']
    T['ini', 'a'] = 's0'; T['ini', 'c0'], T['ini', 'c1'] = cad
    for i in range(m):
        T[f's{i}', 'a'] = f't{i}'; T[f't{i}', 'b'] = f's{i+1}' if i < m - 1 else G; T[f't{i}', 'c0'], T[f't{i}', 'c1'] = cad
        L[f's{i}', 'a'] = [f'e{i}_{j}' for j in range(m) if (min(i, j), max(i, j)) in A]
        for j in range(m): T[f'e{i}_{j}', 'a'] = f's{j}'
    T['muerto', 'a'] = 'muerto'; return T, L, 'ini', G
def llega2(T, s, G):
    v = {s}; P = [s]
    while P:
        x = P.pop()
        if x == G: return True
        for y in sal.get(x, ()):
            z = T[y]
            if z not in v: v.add(z); P.append(z)
    return False
def grafos():
    global sal
    for m in (2, 3, 4):
        t = mal = 0; todas = list(itertools.combinations(range(m), 2))
        for B in range(1 << len(todas)):
            A = {a for i, a in enumerate(todas) if B >> i & 1}; T, L, s0, G = reduccion(m, A); sal = {}
            for q in T: sal.setdefault(q[0], []).append(q)
            malos = {}; M = [(q, x) for q in L for x in L[q]]
            for D in [(a,) for a in M] + [c for c in itertools.combinations(M, 2) if c[0][0] != c[1][0]]:
                W = dict(T); W.update(D)
                if not llega2(W, s0, G): continue
                for q, x in D:
                    if not llega2(W, x, G): malos.setdefault(q, set()).add(frozenset(d[0] for d in D))
            def minimo(camino):
                F = set(); vis = set()
                for q in camino: F |= {D for D in malos.get(q, ()) if not D & vis}; vis.add(q)
                U = sorted({q for D in F for q in D})
                for j in range(len(U) + 1):
                    for Q in itertools.combinations(U, j):
                        if all(D & set(Q) for D in F): return j
            def caminos(s, p):
                if s == G: yield p; return
                for q in sal.get(s, ()): yield from caminos(T[q], p + [q])
            pr = min(minimo(p) for p in caminos(s0, [])); vc = next(j for j in range(m + 1) if any(all(a in Q or b in Q for a, b in A) for Q in itertools.combinations(range(m), j)))
            t += 1; mal += pr != vc
        print(f'reduccion: los {t} grafos de {m} vertices, prima_2 = cubierta minima en todos salvo {mal}')
if __name__ == '__main__':
    q = sys.argv[1]
    tres() if q == 'tres' else grafos() if q == 'grafos' else cuatro(int(sys.argv[2]), float(sys.argv[3]))
