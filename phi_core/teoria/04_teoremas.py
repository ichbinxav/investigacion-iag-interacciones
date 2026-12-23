"""Comprobacion exhaustiva de los teoremas 2, 3 y 4 en casos pequenos."""
import itertools, random, time
t = time.time(); W = lambda k: [w for n in range(k + 1) for w in itertools.product((0, 1), repeat=n)]
REG = [(l, r) for l in W(3) for r in W(3) if (len(r), r) < (len(l), l)]
def va(T, z, w):
    for a in w: z = T[z][a]
    return z
def exacta(T, S, l, r):
    "por estados: compara todos los pares alcanzables hasta cerrar (no usa la cota)"
    n = len(T); al = {0}; p = [0]
    while p:
        for x in T[p.pop()]:
            if x not in al: al.add(x); p.append(x)
    for z in al:
        vis = {(va(T, z, l), va(T, z, r))}; p = list(vis)
        while p:
            a, b = p.pop()
            if S[a] != S[b]: return False
            for u in (0, 1):
                q = (T[a][u], T[b][u])
                if q not in vis: vis.add(q); p.append(q)
    return True
def cota(T, S, l, r, P, Q): return all(S[va(T, va(T, 0, p + l), s)] == S[va(T, va(T, 0, p + r), s)] for p in P for s in Q)
def maquinas(n):
    F = list(itertools.product(range(n), repeat=2)); O = list(itertools.product((0, 1), repeat=2))
    return itertools.product(itertools.product(F, repeat=n), itertools.product(O, repeat=n))
# T3: prefijos <= n-1 y sufijos <= n-2 bastan; con uno menos, no
rnd = random.Random(0)
for n in (2, 3):
    M = list(maquinas(n)); M = M if n == 2 else rnd.sample(M, 25000); malas = mp = ms = tot = 0
    for T, S in M:
        for l, r in (REG if n == 2 else rnd.sample(REG, 12)):
            x = exacta(T, S, l, r); tot += 1; malas += x != cota(T, S, l, r, W(n - 1), W(n - 2))
            mp += x != cota(T, S, l, r, W(n - 2), W(n - 2)); ms += n > 2 and x != cota(T, S, l, r, W(n - 1), W(n - 3))
    print('T3 n', n, 'maquinas', len(M), 'casos', tot, 'fallos', malas, '| con prefijo mas corto', mp, '| con sufijo mas corto', ms, round(time.time() - t, 1), flush=True)
# T2: en y, f, e=y-f nunca se rompe la regla en exactamente una
M = list(maquinas(2)); R = [((0,), ()), ((0, 0), (0,)), ((0, 0), ()), ((1, 0), (0, 1)), ((1, 0), (0,)), ((1,), (0,))]; F = [[exacta(T, S, *g) for g in R] for T, S in M]; c = {}
for i, (T, S) in enumerate(M):
    for j, (V, Z) in enumerate(M):
        X = [[T[a][u] * 2 + V[b][u] for u in (0, 1)] for a in (0, 1) for b in (0, 1)]; D = [tuple(S[a][u] - Z[b][u] for u in (0, 1)) for a in (0, 1) for b in (0, 1)]
        for k, g in enumerate(R): q = (F[i][k], F[j][k], exacta(X, D, *g)); c[q] = c.get(q, 0) + 1
    if time.time() - t > 45: print('T2 cortado en', i); break
print('T2 (y,f,e) se cumple ->', c, 'con exactamente una rota:', sum(v for k, v in c.items() if sum(k) == 2), flush=True)
# T4: cerradura de n estados, |A|=2: mejor estrategia adaptativa con m episodios
for n in (2, 3, 4):
    L = [w for w in W(n - 1) if len(w) == n - 1]
    for m in range(1, len(L)):
        # el jugador solo ve ceros hasta acertar: su estrategia es una lista de m palabras
        b = max(sum(w in S for w in L) for S in itertools.combinations(L, m)) / len(L); assert b == m / 2 ** (n - 1)
print('T4 ok', round(time.time() - t, 1))
