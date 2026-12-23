"""Refutacion, circuitos XOR (PHI-95..98 y 99..101). Codigo propio: matrices como un entero de n*n bits, numba.
1) 812 / 684 / 579 y cuanto CUESTA el 'mejor Gauss' que propone el revisor frente a recorrer el grupo entero.
2) 330.504: coste bidireccional por objetivo para los 20.160 estados -> que probabilidad tenia de salir por azar.
3) 128.904 y 40.824 con semilla 99, y lo mismo con otras semillas."""
import numpy as np, random, heapq, itertools, sys, statistics as st
from numba import njit
from time import perf_counter as T
def ops(n): return [(i, j) for i in range(n) for j in range(n) if i != j]
def ident(n): return tuple(1 << i for i in range(n))
def bfs(n):
    O = ops(n); d = {ident(n): 0}; cola = [ident(n)]
    for a in cola:
        for i, j in O:
            b = a[:i]+(a[i]^a[j],)+a[i+1:]
            if b not in d: d[b] = d[a]+1; cola.append(b)
    return d, cola
def tr(a): return tuple(sum((r >> j & 1) << i for i, r in enumerate(a)) for j in range(len(a)))
def inv(a):
    n = len(a); m = [r | 1 << (n+i) for i, r in enumerate(a)]
    for c in range(n):
        p = next(i for i in range(c, n) if m[i] >> c & 1); m[c], m[p] = m[p], m[c]
        for i in range(n):
            if i != c and m[i] >> c & 1: m[i] ^= m[c]
    return tuple(r >> n for r in m)
def gj(a, orden, swap):
    a = list(a); k = 0
    for t, c in enumerate(orden):
        if not a[c] >> c & 1:
            p = next(i for i in orden[t+1:] if a[i] >> c & 1)
            if swap: a[c], a[p] = a[p], a[c]; k += 3
            else: a[c] ^= a[p]; k += 1
        for i in orden:
            if i != c and a[i] >> c & 1: a[i] ^= a[c]; k += 1
    return k
def mejor(a, ords):
    f = (a, tr(a), inv(a), tr(inv(a))); return min(gj(z, o, False) for z in f for o in ords)
print('--- 1. Gauss')
for n in (3, 4):
    d, est = bfs(n); base = tuple(range(n)); ords = list(itertools.permutations(range(n))); opt = sum(d.values())
    M = est if n == 3 else random.Random(1).sample(est, 1500); o = sum(d[a] for a in M)
    tb, tg, t1 = [], [], []
    for _ in range(5 if n == 3 else 2):
        t = T(); bfs(n); tb.append(T()-t)
        t = T(); g = [mejor(a, ords) for a in M]; tg.append(T()-t)
        t = T(); [gj(a, base, False) for a in M]; t1.append(T()-t)
    print(f'GL({n},2): {len(est)} matrices, optimo {opt}; muestra {len(M)}: optimo {o}, intercambio=3 -> {sum(gj(a,base,True) for a in M)}, sumando fila -> {sum(gj(a,base,False) for a in M)}, mejor de 4 formas x {len(ords)} ordenes -> {sum(g)} (+{100*(sum(g)/o-1):.1f} %)')
    print(f'   tiempo: grupo ENTERO con distancias {1e3*st.median(tb):.2f} ms; mejor Gauss sobre la muestra {1e3*st.median(tg):.1f} ms = {1e6*st.median(tg)/len(M):.0f} us por matriz; Gauss simple {1e6*st.median(t1)/len(M):.1f} us')
print('--- 2. bidireccional en GL(4,2)')
d, est = bfs(4); idx = {a: i for i, a in enumerate(est)}; O = ops(4)
V = np.array([[idx[a[:i]+(a[i]^a[j],)+a[i+1:]] for i, j in O] for a in est], np.int32); D = np.array([d[a] for a in est])
@njit
def bidi(V, t, toca):
    N, k = V.shape
    if t == 0: return 0, 0
    L = np.zeros(N, np.uint8); A = np.empty(N, np.int32); B = np.empty(N, np.int32); A[0] = 0; B[0] = t; L[0] = 1; L[t] = 2
    a0, a1, b0, b1 = 0, 1, 0, 1; e = 0; prof = 0
    while True:
        prof += 1; hit = False; izq = a1-a0 <= b1-b0; yo = 1 if izq else 2; q = A if izq else B
        ini, fin = (a0, a1) if izq else (b0, b1); w = fin
        for x in range(ini, fin):
            for y in V[q[x]]:
                e += 1
                if L[y] == 0: L[y] = yo; q[w] = y; w += 1
                elif L[y] != yo:
                    if toca: return prof, e
                    hit = True
        if hit: return prof, e
        if izq: a0, a1 = fin, w
        else: b0, b1 = fin, w
C = np.array([bidi(V, t, False) for t in range(len(est))]); K = np.array([bidi(V, t, True) for t in range(len(est))])
assert (C[:, 0] == D).all() and (K[:, 0] == D).all(); C = C[:, 1]; K = K[:, 1]
print('coste medio por objetivo: capa completa', C.mean(), ' corta al tocar', K.mean(), '| el mapa (241.920) compensa desde', 241920/C.mean(), 'y', 241920/K.mean(), 'objetivos AL AZAR')
def lote(s, n=100): r = random.Random(s); return [r.choice(range(len(est))) for _ in range(n)]
print('semilla 96, 100 objetivos:', C[lote(96)].sum(), 'capa;', K[lote(96)].sum(), 'al tocar')
tot = np.array([C[lote(s)].sum() for s in range(20000)]); print('20.000 semillas, 100 objetivos: media', tot.mean(), 'sd', tot.std(), 'dan justo 330.504:', int((tot == 330504).sum()), 'semillas', np.flatnonzero(tot == 330504)[:20])
for n in (20, 30, 40, 50, 60, 80, 100, 120, 150, 200):
    h = [s for s in range(20000) if C[lote(s, n)].sum() == 330504] if n in (100,) else [s for s in list(range(0, 154))+[2026] if C[lote(s, n)].sum() == 330504]
    print('  n', n, 'esperado', round(n*C.mean()), 'semillas 0-153 que aciertan:', [x for x in h if x < 154])
np.save('/private/tmp/claude-501/s/366774785156/scratchpad/r1_V.npy', V)
print('--- 3. A* con proyecciones, semilla 99')
def proy(c1, c2):
    ini = tuple((r >> c1 & 1) | (r >> c2 & 1) << 1 for r in ident(4)); q = [ini]; z = {ini: 0}
    for a in q:
        for i, j in O:
            b = a[:i]+(a[i]^a[j],)+a[i+1:]
            if b not in z: z[b] = z[a]+1; q.append(b)
    return z
Pz = [(c, proy(*c)) for c in itertools.combinations(range(4), 2)]; print('estados por proyeccion', {len(z) for _, z in Pz})
hf = np.array([sum(x != y for x, y in zip(a, ident(4))) for a in est]); hp = np.array([max(z[tuple((r >> c[0] & 1) | (r >> c[1] & 1) << 1 for r in a)] for c, z in Pz) for a in est])
hm = np.maximum(hf, hp); assert (hm <= D).all(); VL = V.tolist()
def astar(t, h):
    g = {t: 0}; q = [(h[t], 0, est[t], t)]; cer = set(); e = 0
    while q:
        f, mg, _, a = heapq.heappop(q)
        if a in cer: continue
        if a == 0: return -mg, e
        cer.add(a)
        for b in VL[a]:
            e += 1
            if g.get(b, 99) > 1-mg: g[b] = 1-mg; heapq.heappush(q, (1-mg+h[b], mg-1, est[b], b))
hf, hp, hm = hf.tolist(), hp.tolist(), hm.tolist()
for s in (99, 42, 100, 101, 98):
    L = lote(s); x = [astar(t, hf) for t in L]; y = [astar(t, hm) for t in L]; assert all(a[0] == b[0] == D[t] for a, b, t in zip(x, y, L))
    print('semilla', s, 'filas', sum(a[1] for a in x), 'maximo con proyecciones', sum(a[1] for a in y), ' bidireccional al tocar', K[L].sum())
