"""31: preguntas que abren preguntas. Leyes = automatas (T siguiente, S salida), inicio en 0.
uso: 31_aperturas.py exhaustivo | balance | carrera | cerradura | ruido"""
import sys, itertools, random, statistics as st
from collections import deque
from functools import lru_cache
def plan(A, B, a, b, tope=10**9):
    "la serie de entradas mas corta en la que A (en a) y B (en b) se contradicen; None si no la hay hasta 'tope'"
    Q = deque([(a, b, ())]); V = {(a, b)}
    while Q:
        x, y, p = Q.popleft()
        if len(p) >= tope: return None
        for u in range(len(A[0][0])):
            if A[1][x][u] != B[1][y][u]: return p + (u,)
            k = (A[0][x][u], B[0][y][u])
            if k not in V: V.add(k); Q.append((*k, p + (u,)))
    return None
def mejor(L, z, vivas, tope=10**9):
    m = None
    for i, j in itertools.combinations(vivas, 2):
        p = plan(L[i], L[j], z[i], z[j], tope if m is None else min(tope, len(m) - 1))
        if p and (m is None or len(p) < len(m)): m = p
    return m
def azar(r, n, U, O): return ([[r.randrange(n) for _ in range(U)] for _ in range(n)], [[r.randrange(O) for _ in range(U)] for _ in range(n)])
def muta(r, M, O):
    T, S = [x[:] for x in M[0]], [x[:] for x in M[1]]; z = r.randrange(len(T)); u = r.randrange(len(T[0]))
    if r.random() < .5: T[z][u] = r.randrange(len(T))
    else: S[z][u] = r.randrange(O)
    return T, S
def cerradura(clave, U, ult=1):
    m = len(clave); return ([[(i + 1) % m if u == clave[i] else 0 for u in range(U)] for i in range(m)], [[ult if i == m - 1 and u == clave[i] else 0 for u in range(U)] for i in range(m)])
def clases(L, V):
    "clases de leyes indistinguibles desde el inicio"
    R = []
    for i in V:
        if all(plan(L[i], L[j], 0, 0) for j in R): R.append(i)
    return len(R)
def corre(L, W, regla, r, tope, largo=12):
    "pasos hasta que las leyes vivas son todas la misma ley"
    V = list(range(len(L))); z = [0] * len(L); w = 0; t = edad = 0; U = len(W[0][0])
    while clases(L, V) > 1:
        if t >= tope: return tope
        u = None; rein = False
        if regla == 'plan':
            p = mejor(L, z, V)
            if p: u = p[0]
            else: rein = True
        else:
            rein = edad >= largo
            if not rein:
                h = {'azar': 0, 'phi': 1, 'h2': 2, 'h3': 3}[regla]
                if h == 1 and r.random() >= .25:
                    d = [1 - max(sum(L[i][1][z[i]][v] == o for i in V) for o in {L[i][1][z[i]][v] for i in V}) / len(V) for v in range(U)]
                    if max(d) > 0: u = r.choice([v for v in range(U) if d[v] == max(d)])
                elif h > 1: p = mejor(L, z, V, h); u = p[0] if p else None
                if u is None: u = r.randrange(U)
        t += 1
        if rein: z = [0] * len(L); w = 0; edad = 0; continue
        edad += 1; o = W[1][w][u]; w = W[0][w][u]; V = [i for i in V if L[i][1][z[i]][u] == o]
        for i in V: z[i] = L[i][0][z[i]][u]
    return t
def exhaustivo():
    "cota de T2: n=2, 2 entradas, 2 salidas, TODAS las parejas; y peor caso del juego con 3 leyes (el mundo contesta lo que quiera)"
    M = [([list(t[:2]), list(t[2:])], [list(s[:2]), list(s[2:])]) for t in itertools.product(range(2), repeat=4) for s in itertools.product(range(2), repeat=4)]
    c = {}
    for A in M:
        for B in M: p = plan(A, B, 0, 0); k = len(p) if p else 0; c[k] = c.get(k, 0) + 1
    print('parejas por longitud del plan (0 = misma ley); cota 3:', dict(sorted(c.items())))
    r = random.Random(1); pe = 0
    def juego(L, z, V):
        p = mejor(L, z, V)
        if not p: return 0
        z = list(z)
        for t, u in enumerate(p[:-1]):
            z = [L[i][0][z[i]][u] if i in V else 0 for i in range(len(L))]
        u = p[-1]; g = {}
        for i in V: g.setdefault(L[i][1][z[i]][u], []).append(i)
        z2 = [L[i][0][z[i]][u] for i in range(len(L))]
        return len(p) + max(juego(L, z2, G) for G in g.values())
    for n, k, N in ((2, 3, 40000), (3, 3, 15000), (3, 4, 8000)):
        pe = 0
        for _ in range(N):
            L = [azar(r, n, 2, 2)]
            while len(L) < k: L.append(muta(r, r.choice(L), 2))
            pe = max(pe, juego(L, [0] * k, list(range(k))))
        print(f'n={n} leyes={k}: peor visto {pe}, cota {(k-1)*(2*n-1)}')
def balance():
    "T1 con numeros: menus fijos y menus con llaves, leyes equiprobables; se recorre todo y se busca una violacion"
    from math import log2
    r = random.Random(2); mal = n = cero = neg = 0; mx = 0
    for _ in range(3000):
        k = r.randint(2, 5); m = r.randint(2, 5); q = [[r.randrange(2) for _ in range(k)] for _ in range(m)]; llave = [r.choice([-1, -1, *range(i)]) if i else -1 for i in range(m)]
        def ops(S, H): return [i for i in range(m) if i not in H and (llave[i] < 0 or llave[i] in H)]
        def parte(S, i): return [T for T in (frozenset(x for x in S if q[i][x] == b) for b in (0, 1)) if T]
        @lru_cache(None)
        def D(S, H): return 0. if len(S) == 1 else min([1 + sum(len(T) / len(S) * D(T, H | {i}) for T in parte(S, i)) for i in ops(S, H)], default=float('inf'))
        S = frozenset(range(k)); P = [(S, frozenset())]; vis = set()
        while P:
            S, H = P.pop()
            if (S, H) in vis or len(S) == 1 or D(S, H) == float('inf'): continue
            vis.add((S, H)); K = lambda S, H: D(S, H) - log2(len(S))
            for i in ops(S, H):
                G = parte(S, i); c = -sum(len(T) / len(S) * log2(len(T) / len(S)) for T in G); H2 = H | {i}; ak = sum(len(T) / len(S) * K(T, H2) for T in G)
                if ak == float('inf'): continue
                ap = K(S, H) - ak; opt = abs(1 + sum(len(T) / len(S) * D(T, H2) for T in G) - D(S, H)) < 1e-9; n += 1
                mal += c + ap > 1 + 1e-9 or (abs(c + ap - 1) < 1e-9) != opt; cero += opt and c < 1e-9; neg += ap < -1e-9; mx = max(mx, ap); P += [(T, H2) for T in G]
    print(f'{n} preguntas en su contexto, violaciones {mal}; optimas que no cierran nada {cero}; con apertura negativa {neg}; mayor apertura {mx:.2f}')
def carrera():
    r = random.Random(3)
    for n in (4, 8, 12):
        for cierto in (True, False):
            R = {k: [] for k in ('azar', 'phi', 'h2', 'h3', 'plan')}
            for s in range(40):
                while True:
                    W = azar(r, n, 3, 2); L = [W] if cierto else []
                    for _ in range(300):
                        if len(L) == 5: break
                        X = muta(r, W, 2)
                        if all(plan(X, Y, 0, 0) for Y in L + [W]): L.append(X)
                    if len(L) == 5: break
                for k in R: R[k].append(corre(L, W, k, random.Random(s), 2000))
            print(f'n={n} verdad en la lista={cierto}: ' + '  '.join(f'{k} {st.mean(v):.1f} (mediana {st.median(v):.0f})' for k, v in R.items()), flush=True)
def cerr():
    r = random.Random(4)
    for m in (2, 3, 4, 5, 6):
        R = {k: [] for k in ('azar', 'phi', 'h2', 'h3', 'plan')}
        for s in range(20):
            c = [r.randrange(3) for _ in range(m)]; B = cerradura(c, 3); A = ([[0] * 3], [[0] * 3]); W = r.choice([A, B])
            for k in R: R[k].append(corre([A, B], W, k, random.Random(s), 3000))
        print(f'cerradura de {m}, 3 teclas: ' + '  '.join(f'{k} {st.mean(v):.0f}' for k, v in R.items()), flush=True)
def ruido(eta=.1):
    "se queda la ley con menos fallos en las discordias; T discordias"
    r = random.Random(5); from math import exp
    for T in (5, 11, 21):
        ok = pasos = 0; N = 300
        for _ in range(N):
            while True:
                A = azar(r, 6, 3, 2); B = muta(r, A, 2)
                if plan(A, B, 0, 0): break
            a = b = d = 0; t = 0; k = 0
            while k < T:
                p = plan(A, B, a, b); t += 1
                if not p: a = b = 0; continue
                u = p[0]; x, y = A[1][a][u], B[1][b][u]; o = x if r.random() >= eta else 1 - x
                if x != y: d += 1 if o == x else -1; k += 1
                a, b = A[0][a][u], B[0][b][u]
            ok += d > 0; pasos += t
        print(f'ruido {eta}, {T} discordias: acierta {ok/N:.3f}, cota {1-exp(-T*(1-2*eta)**2/2):.3f}, pasos {pasos/N:.1f}')
{'exhaustivo': exhaustivo, 'balance': balance, 'carrera': carrera, 'cerradura': cerr, 'ruido': ruido}[sys.argv[1]]()
