"""Rival fuerte para 30: automata con pesos (rango de la matriz de Hankel, algebra modulo primo). NO busca relojes ni parte nada.
Mismos mundos, semillas, tope y palabras de examen que 30_aprende.py."""
import importlib.util, os, random, statistics as st, sys
sp = importlib.util.spec_from_file_location('a30', os.path.join(os.path.dirname(os.path.abspath(__file__)), '30_aprende.py')); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
Q = 2**31 - 1
def resuelve(F, y):
    "c con sum c_i F_i = y (mod Q), o None. F: filas independientes"
    n = len(F); m = len(y); G = [[F[i][j] % Q for i in range(n)] + [y[j] % Q] for j in range(m)]; r = 0
    for c in range(n):
        p = next((i for i in range(r, m) if G[i][c]), None)
        assert p is not None
        G[r], G[p] = G[p], G[r]; v = pow(G[r][c], -1, Q); G[r] = [x * v % Q for x in G[r]]
        for i in range(m):
            if i != r and G[i][c]: k = G[i][c]; G[i] = [(x - k * z) % Q for x, z in zip(G[i], G[r])]
        r += 1
    return None if any(G[i][n] for i in range(r, m)) else [G[i][n] for i in range(n)]
def pesos(M, r, tope, azar=60):
    memo = {}; K = range(M.k)
    def o(w):
        if w not in memo:
            if M.n > tope: raise A.Tope
            memo[w] = M(w)
        return memo[w]
    S = [()]; E = [()]
    while o(()) == 0 and len(E) == 1 and not any(o(e) for e in E): E.append(tuple(r.randrange(M.k) for _ in range(3)))
    while True:
        T = {}; i = 0; fila = lambda w: [o(w + e) for e in E]
        while i < len(S):
            for a in K:
                if (i, a) in T: continue
                c = resuelve([fila(s) for s in S], fila(S[i] + (a,)))
                if c is None: S.append(S[i] + (a,)); c = [0] * (len(S) - 1) + [1]
                T[i, a] = c
            i += 1
        def paso(c, a):
            z = [0] * len(S)
            for i, x in enumerate(c):
                if x:
                    for j, y in enumerate(T[i, a]): z[j] = (z[j] + x * y) % Q
            return z
        val = lambda c, e: sum(x * o(S[i] + e) for i, x in enumerate(c) if x) % Q
        def pred(w):
            c = [1] + [0] * (len(S) - 1)
            for a in w: c = paso(c, a)
            return val(c, ())
        for _ in range(azar):
            w = tuple(r.choice(K) for _ in range(r.randint(1, 25)))
            if pred(w) != o(w) % Q:
                C = [[1] + [0] * (len(S) - 1)]
                for a in w: C.append(paso(C[-1], a))
                lo, hi = 0, len(w); v = o(w) % Q                       # val(C[lo],w[lo:])=v, val(C[hi],w[hi:])!=v
                while hi - lo > 1:
                    m = (lo + hi) // 2
                    if val(C[m], w[m:]) == v: lo = m
                    else: hi = m
                E.append(w[hi:]); break
        else: return pred, len(S)
N = int(sys.argv[1])
F = [('suma', (3, 4, 5)), ('suma', (5, 6, 7)), ('dia', (3, 4, 5)), ('dia', (5, 6, 7)), ('puerta', (3, 4, 5))]
for modo, t in [F[int(i)] for i in (sys.argv[2] if len(sys.argv) > 2 else '01234')]:
    R = []
    for s in range(N):
        r = random.Random(s); M = A.Mundo(r, t, modo); r = random.Random(s + 10**6)
        try: p, n = pesos(M, r, 400000)
        except A.Tope: continue
        c = M.n; W = [tuple(r.randrange(M.k) for _ in range(60)) for _ in range(300)]; R.append((c, sum(p(w) == M(w) % Q for w in W) / 300, n))
    L = [x for x in (A.uno(s, t, modo, 'relojes', 400000) for s in range(N)) if x]
    print(modo, t, f'PESOS acaban {len(R)}/{N} mediana {st.median(x[0] for x in R)} max {max(x[0] for x in R)} peor acierto {min(x[1] for x in R):.3f} rango {st.median(x[2] for x in R)} mundos con acierto 1: {sum(x[1] == 1 for x in R)} | RELOJES {len(L)}/{N} mediana {st.median(x[0] for x in L)} max {max(x[0] for x in L)}', flush=True)
