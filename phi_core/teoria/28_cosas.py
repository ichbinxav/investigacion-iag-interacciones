"""Problema 28. Mundo de lugares: V visibles (0..n-1) y k escondidos; cada accion u es una permutacion f_u de los lugares; el contenido de p pasa a f_u(p).
sigue(w)[x] = lugar visible donde acaba lo que estaba en x tras la palabra w, -1 si acaba escondido, None si faltan datos."""
import itertools, math, random, sys
class Falta(Exception): pass
def mapa(n, a, sigue):
    "devuelve T[p][u] sobre visibles + escondidos descubiertos. No recibe k. Para solo cuando la tabla esta cerrada"
    nom = [(x, ()) for x in range(n)]; sal = [((), x) for x in range(n)]; T = []; p = 0
    def D(w, x):
        d = sigue(w)[x]
        if d is None: raise Falta(w)
        return d
    while p < len(nom):
        x, w0 = nom[p]; T.append([])
        for u in range(a):
            w = w0 + (u,); d = D(w, x)
            if d < 0:
                d = next((q for q in range(n, len(nom)) if D(w + sal[q][0], x) == sal[q][1]), None)
                if d is None:
                    d = len(nom); r = ()
                    while True:
                        r += (u,); v = D(w + r, x)
                        if v >= 0: s = (r, v); break
                        if p >= n and D(w + r + sal[p][0], x) == sal[p][1]: s = (r + sal[p][0], sal[p][1]); break
                    nom.append((x, w)); sal.append(s)
            T[p].append(d)
        p += 1
    return T
class Exacto:
    "sigue() sin error, y cuenta palabras distintas"
    def __init__(s, n, F): s.n, s.F, s.W = n, F, set()
    def __call__(s, w):
        s.W.add(w); o = []
        for x in range(s.n):
            for u in w: x = s.F[u][x]
            o.append(x if x < s.n else -1)
        return o
def igual(n, F, T):
    "isomorfismo que fija los visibles, sobre lo alcanzable; devuelve k alcanzable o None"
    m = {x: x for x in range(n)}; c = list(range(n))
    for p in c:
        for u in range(len(F)):
            q = F[u][p]; t = T[m[p]][u]
            if q in m:
                if m[q] != t: return None
            else:
                if t in m.values(): return None
                m[q] = t; c.append(q)
    return len(c) - n if len(c) == len(T) else None
def cota(a, k): return a * (1 + k) ** 2 + 2 * k * k
def exhaustivo():
    for n, k, a in [(1, 1, 2), (1, 2, 2), (1, 3, 2), (2, 2, 2), (1, 4, 2), (2, 3, 2), (1, 2, 3), (2, 2, 3)]:
        P = list(itertools.permutations(range(n + k))); tot = mal = 0; mw = ml = 0
        for F in itertools.product(P, repeat=a):
            S = Exacto(n, F); T = mapa(n, a, S); kk = igual(n, F, T); tot += 1
            if kk is None or len(S.W) > cota(a, kk) or max(map(len, S.W)) > kk * kk + kk + 1: mal += 1
            else: mw = max(mw, len(S.W)); ml = max(ml, max(map(len, S.W)))
        print(f'visibles {n} escondidos {k} acciones {a}: mundos {tot} fallos {mal}; palabras max {mw} (cota {cota(a,k)}), largo max {ml} (cota {k*k+k+1})', flush=True)
def sin_reversible():
    "cuantas leyes NO inyectivas tienen dos escondidos con salida y sin nada que los distinga"
    for n, k, a in [(1, 2, 1), (1, 2, 2), (1, 3, 1)]:
        N = n + k; W = [w for l in range(1, 7) for w in itertools.product(range(a), repeat=l)]; c = {True: [0, 0], False: [0, 0]}
        for F in itertools.product(itertools.product(range(N), repeat=N), repeat=a):
            firma = []
            for p in range(n, N):
                f = []
                for w in W:
                    q = p
                    for u in w: q = F[u][q]
                    f.append(q if q < n else -1)
                firma.append(tuple(f))
            viv = [f for f in firma if max(f) >= 0]; iny = all(len(set(f)) == N for f in F); c[iny][0] += 1; c[iny][1] += len(set(viv)) < len(viv)
        print(f'n={n} k={k} a={a}: reversibles con gemelos {c[True][1]}/{c[True][0]}; no reversibles con gemelos {c[False][1]}/{c[False][0]}', flush=True)
class Mundo:
    "n casillas a la vista, k detras de la cortina, c colores; al empezar, colores al azar"
    def __init__(s, sem, n=4, k=2, a=2, c=3, ruido=0.):
        r = s.r = random.Random(sem); s.n, s.N, s.c, s.ruido = n, n + k, c, ruido; s.tol = 0
        while True:
            s.F = [r.sample(range(s.N), s.N) for _ in range(a)]
            if igual(n, s.F, mapa(n, a, Exacto(n, s.F))) == k: break
        s.forma = dict(entrada=[(0, a - 1, True)], salida=['entero'] * n)
    def _ve(s): return tuple(s.r.randrange(s.c) if s.r.random() < s.ruido else x for x in s.z[:s.n])
    def reset(s): s.z = [s.r.randrange(s.c) for _ in range(s.N)]; return s._ve()
    def _tras(s, u):
        z = [0] * s.N
        for p, q in enumerate(s.F[u[0]]): z[q] = s.z[p]
        return z
    def limpio(s, u): return tuple(s._tras(u)[:s.n])
    def step(s, u): s.z = s._tras(u); return s._ve()
def estadistico(M=300, delta=.05):
    "aprende con reinicios de verdad, mirando solo colores; r_i = techo(log_c(2 n^2 i^2/delta))"
    mal = 0; obs = []
    for sem in range(M):
        k = 1 + sem % 3; m = Mundo(sem, n=3, k=k, a=2, c=3); memo = {}; g = [0]
        def sigue(w):
            if w not in memo:
                i = len(memo) + 1; r = math.ceil(math.log(2 * 9 * i * i / delta, 3)); C = [[True] * 3 for _ in range(3)]
                for _ in range(r):
                    o = m.reset(); g[0] += 1 + len(w)
                    for u in w: e = m.step((u,))
                    for x in range(3):
                        for v in range(3): C[x][v] &= o[x] == e[v]
                memo[w] = [next((v for v in range(3) if C[x][v]), -1) for x in range(3)]
            return memo[w]
        mal += igual(3, m.F, mapa(3, 2, sigue)) is None; obs.append((k, g[0]))
    print(f'estadistico: mapas mal {mal}/{M} (prometido <= {delta}); observaciones medias por k:', {k: round(sum(g for q, g in obs if q == k) / sum(q == k for q, _ in obs)) for k in (1, 2, 3)})
if __name__ == '__main__': exhaustivo(); sin_reversible(); estadistico()
