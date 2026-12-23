"""Maquina que se demuestra lo que ha aprendido: T3 en mundos r-locales al azar. Uso: 37_demuestra.py azar | terco | espejo | hueco | tope"""
import itertools, random, sys, time
def mundo(n, r, A, g):
    "cada mando y cosa: r padres al azar y una tabla; 40% de reglas son 'se queda igual'"
    T = []
    for a in range(A):
        L = []
        for v in range(n):
            S = tuple(sorted(g.sample(range(n), r)))
            if g.random() < .4: S = tuple(sorted({v} | set(g.sample([u for u in range(n) if u != v], r-1)))); t = {p: p[S.index(v)] for p in itertools.product((0, 1), repeat=r)}
            else: t = {p: g.randint(0, 1) for p in itertools.product((0, 1), repeat=r)}
            L.append((S, t))
        T.append(L)
    return T
def paso(T, x, a): return tuple(t.get(tuple(x[i] for i in S), 0) for S, t in T[a])
class Sabe:
    "datos -> leyes vivas de cada (mando, cosa): todos los grupos de r padres que no se contradicen"
    def __init__(s, n, r, A): s.n, s.r, s.A = n, r, A; s.D = [{} for _ in range(A)]; s.V = [[{S: {} for S in itertools.combinations(range(n), r)} for _ in range(n)] for _ in range(A)]
    def mete(s, x, a, y):
        if x in s.D[a]: return
        s.D[a][x] = y
        for v in range(s.n):
            for S in list(s.V[a][v]):
                t = s.V[a][v][S]; p = tuple(x[i] for i in S)
                if t.setdefault(p, y[v]) != y[v]: del s.V[a][v][S]
    def posibles(s, x, a, v):
        o = set()
        for S, t in s.V[a][v].items():
            y = t.get(tuple(x[i] for i in S))
            if y is None: return {0, 1}
            o.add(y)
            if len(o) == 2: break
        return o
    def ley(s):
        if any(not V for L in s.V for V in L): return None                     # ninguna ley r-local cuadra: r queda refutado
        return [[next(iter(V.items())) for V in L] for L in s.V]
def recorre(suc, s0):
    C = {s0: None}; Q = [s0]
    for x in Q:
        for a, y in suc(x):
            if y not in C: C[y] = (x, a); Q.append(y)
    return C, Q
def demuestra(w, n, r, A, frase=None):
    "bucle de T3. Devuelve episodios, observaciones, conducta demostrada (o None si r refutado) y cuando se demostro la frase"
    k = Sabe(n, r, A); s0 = (0,)*n; ep = obs = 0; antes = None
    while True:
        h = k.ley()
        if h is None: return ep, obs, None, antes
        if frase and antes is None:
            def suc(x):
                for a in range(A):
                    for y in itertools.product(*[k.posibles(x, a, v) for v in range(n)]): yield a, y
            C = {s0}; Q = [s0]; ok = frase(s0)
            for x in Q:
                if not ok: break
                for _, y in suc(x):
                    if not frase(y): ok = False; break
                    if y not in C: C.add(y); Q.append(y)
            if ok: antes = obs
        C, Q = recorre(lambda x: [(a, paso(h, x, a)) for a in range(A)], s0)
        m = next(((x, a) for x in Q for a in range(A) if any(len(k.posibles(x, a, v)) > 1 for v in range(n))), None)
        if m is None: return ep, obs, (C, h), antes
        x, a = m; cam = [a]
        while C[x]: x, b = C[x]; cam.append(b)
        z = s0; ep += 1
        for b in reversed(cam):
            y = paso(w, z, b); k.mete(z, b, y); obs += 1; bien = y == paso(h, z, b); z = y
            if not bien: break
def azar(rv, rs, n, A, N, sem):
    g = random.Random(sem); t0 = time.time(); fa = ref = 0; R_ = []; E = []; O = []; Fr = []; ex = 0; cota = 0
    for _ in range(N):
        if time.time()-t0 > 30: break
        w = mundo(n, rv, A, g); C, Q = recorre(lambda x: [(a, paso(w, x, a)) for a in range(A)], (0,)*n)
        nunca = [(v, 1) for v in range(n) if all(x[v] == 0 for x in Q)]; fr = (lambda x, v=nunca[0][0]: x[v] == 0) if nunca else None
        ep, ob, B, an = demuestra(w, n, rs, A, fr); ex += 1
        if B is None: ref += 1; continue
        fa += set(B[0]) != set(C) or any(paso(B[1], x, a) != paso(w, x, a) for x in Q for a in range(A))     # conducta entera, no solo estados
        k = min(2*rs, n); pat = len({(T, tuple(x[i] for i in T)) for x in Q for T in itertools.combinations(range(n), k)})
        cota += ep > A*pat
        R_.append(len(Q)*A); E.append(ep); O.append(ob)
        if fr and an is not None: Fr.append((an, ob, len(Q)*A))
    md = lambda L: sorted(L)[len(L)//2] if L else None
    print(f'n={n} r real={rv} r supuesto={rs} mundos={ex}: conductas falsas {fa}, r refutado {ref}, cota rota {cota}; medianas: casillas alcanzables {md(R_)}, episodios {md(E)}, observaciones {md(O)}; frases {len(Fr)}: demostrada en {md([f[0] for f in Fr])}, conducta entera en {md([f[1] for f in Fr])}; {time.time()-t0:.0f}s', flush=True)
def espejo(n, sem, roto=False, T=4000):
    "2m cosas: dos registros que desplazan la misma entrada. Frase: las dos mitades son siempre iguales. Certificado LOCAL (T4), r=1, sin recorrer 2^m estados"
    m = n//2; g = random.Random(sem)
    def w(x, a):
        if a < 2: y = (a,)+x[:m-1]+(a,)+x[m:n-1]
        else: y = tuple(1-b for b in x)
        if roto and all(x): y = (y[0],)+y[1:-1]+(1-y[-1],)
        return y
    k = Sabe(n, 1, 3); z = (0,)*n; prox = 25
    for t in range(1, T+1):
        a = g.randrange(3); y = w(z, a); k.mete(z, a, y); z = y
        if t < prox: continue
        prox = int(t*1.15)+1; h = k.ley()
        if h is None: return t, 'r refutado'
        P = {}
        for S in itertools.combinations(range(n), 2):
            i, j = S; P[S] = set.intersection(*[{(x[i], x[j]) for x in D} for D in k.D])
        ok = all((0, 0) in P[S] for S in P)
        for S in P:
            if not ok: break
            for a in range(3):
                (Si,), ti = h[a][S[0]]; (Sj,), tj = h[a][S[1]]
                L = [(p, p) for p in (0, 1)] if Si == Sj else ([p for p in P[(Si, Sj)]] if Si < Sj else [(q, p) for p, q in P[(Sj, Si)]])
                if any((ti.get((p,)), tj.get((q,))) not in P[S] for p, q in L): ok = False; break
        if ok: return t, 'cerrado', all(P[(i, i+m)] <= {(0, 0), (1, 1)} for i in range(m))
    return T, 'sin cerrar'
def hueco():
    "T5: cosas (x1,x2,u,v). Dos leyes vivas, las dos cumplen la frase, y el punto a punto no la demuestra"
    def w(q, x, a):
        x1, x2, u, v = x
        return [(x1, x2, u, x[q]), (x2, x1, v, 0), (0, 0, u, v), (1, 1, u, v)][a]   # probar, cruzar, poner 00, poner 11
    s0 = (1, 0, 0, 0); mala = lambda x: x == (0, 1, 1, 1); k = Sabe(4, 1, 4); R = [recorre(lambda x: [(a, w(q, x, a)) for a in range(4)], s0)[1] for q in (0, 1)]
    for x in set(R[0]) & set(R[1]):
        for a in range(4):
            if a or x[0] == x[1]: k.mete(x, a, w(0, x, a)); assert w(0, x, a) == w(1, x, a)
    dud = [(a, v, list(k.V[a][v])) for a in range(4) for v in range(4) if len(k.V[a][v]) > 1 or any(len(t) < 2 for t in k.V[a][v].values())]
    P = recorre(lambda x: [(a, y) for a in range(4) for y in itertools.product(*[k.posibles(x, a, v) for v in range(4)])], s0)[1]
    print('reglas con mas de un padre vivo o tabla incompleta', dud, '| la frase falla en cada ley viva:', [any(map(mala, r)) for r in R], '| falla punto a punto:', any(map(mala, P)))
if __name__ == '__main__':
    q = sys.argv[1]
    if q == 'hueco': hueco()
    if q == 'azar': azar(1, 1, 7, 3, 150, 1); azar(2, 2, 6, 2, 60, 2)
    if q == 'tope':
        for rv, n, A, N, sem in ((1, 7, 3, 60, 1), (2, 6, 2, 60, 2), (1, 9, 4, 25, 5)): azar(rv, rv, n, A, N, sem); azar(rv, n, n, A, N, sem)      # misma tanda sin suponer localidad
    if q == 'terco': azar(2, 1, 6, 2, 150, 3); azar(3, 2, 6, 2, 50, 4)
    if q == 'espejo':
        for n in (10, 20, 40):
            t0 = time.time(); print(n, [espejo(n, s) for s in range(5)], f'{time.time()-t0:.0f}s', flush=True)
        print('roto n=10', [espejo(10, s, True) for s in range(8)]); print('roto n=40', [espejo(40, s, True) for s in range(3)])
