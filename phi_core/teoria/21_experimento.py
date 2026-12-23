"""21. Una sola oportunidad, ley con mentiras al azar, y comprobar una casilla cuesta 1. uso: 21_experimento.py MUNDOS [0..7 = que fila] [semilla]
Rivales: nada; todo (comprueba cada paso del plan); vecino (solo pasos que podrian caer directamente en un estado sin salida, y elige la ruta con menos pasos asi); azar (tantas como la prima, al azar en el plan).
Prima: camino con menos pasos criticos (k=1) y los comprueba. Margen2: lo mismo, pero critico = menos de 2 rutas de vuelta sin parejas en comun (teorema 3).
Tras cada sorpresa todos corrigen la ley y vuelven a planear."""
import sys, random, heapq
def rejilla(r, corr, n=7):
    "movimientos en rejilla. fosos: no se sale. corr: casillas de corriente, donde las 4 entradas llevan al mismo vecino"
    C = [(i, j) for i in range(n) for j in range(n)]; I = {c: i for i, c in enumerate(C)}; S = {}; T = {}; L = {}
    foso = {c for c in C[1:-1] if r.random() < .10}; cor = {c: r.randrange(4) for c in C[1:-1] if c not in foso and r.random() < corr}
    def v(c, d): e = (c[0] + (0, 0, 1, -1)[d], c[1] + (1, -1, 0, 0)[d]); return I[e if e in I else c]
    for c in C:
        i = I[c]
        for u in range(4): T[i, u] = i if c in foso or c == C[-1] else v(c, cor.get(c, u))
        for u in range(4): L[i, u] = [] if c in foso or c == C[-1] else sorted({i, *[v(c, d) for d in range(4)]} - {T[i, u]})
    return T, L, 0, len(C) - 1
def alcanza(T, G, sin=None):
    "estados que llegan a G"
    P = {}
    for q, y in T.items():
        if q != sin: P.setdefault(y, []).append(q[0])
    v = {G}; Q = [G]
    for y in Q:
        for x in P.get(y, ()):
            if x not in v: v.add(x); Q.append(x)
    return v
def critica(T, L, G, s, q, memo):
    "puede una mentira en q dejarme tirado habiendo salvacion desde s?"
    if q not in memo:
        base = alcanza(T, G, q)                          # sin usar q: quien llega de todos modos
        memo[q] = any(x not in base and s in base for x in L[q])     # si x no llega sin q, tampoco con q->x: entrar en q devuelve a x
    return memo[q]
def rutas(T, G, x, tope, sin=None):
    "hasta 'tope' rutas de x a G sin parejas en comun (flujo)"
    if x == G: return tope
    usa = set(); r = 0
    while r < tope:
        ent = {}
        for q in usa: ent.setdefault(T[q], []).append(q)
        pad = {x: None}; Q = [x]
        for y in Q:
            for q in [(y, u) for u in range(4)]:
                z = T[q]
                if q != sin and q not in usa and z not in pad: pad[z] = (y, q, 1); Q.append(z)
            for q in ent.get(y, ()):
                if q[0] not in pad: pad[q[0]] = (y, q, 0); Q.append(q[0])
            if G in pad: break
        if G not in pad: return r
        y = G
        while pad[y]: a, q, d = pad[y]; usa.add(q) if d else usa.discard(q); y = a
        r += 1
    return r
def floja(T, L, G, q, memo):
    "algun aterrizaje de q con menos de 2 rutas de vuelta sin contar q"
    if ('m', q) not in memo:
        def n(x):
            if x not in memo: memo[x] = rutas(T, G, x, 3)
            return rutas(T, G, x, 2, q) if memo[x] == 2 else memo[x]
        memo['m', q] = any(n(x) < 2 for x in L[q])
    return memo['m', q]
def camino(T, G, s, peso):
    D = {s: (0, 0)}; pad = {}; H = [(0, 0, s)]
    while H:
        w, l, x = heapq.heappop(H)
        if x == G: break
        if (w, l) > D[x]: continue
        for u in range(4):
            y = T[x, u]; d = (w + peso((x, u)), l + 1)
            if y != x and (y not in D or d < D[y]): D[y] = d; pad[y] = (x, u); heapq.heappush(H, (*d, y))
    if G not in D: return None
    p = []; y = G
    while y != s: p.append(pad[y]); y = pad[y][0]
    return p[::-1]
def vive(modo, T, W, L, s, G, r):
    T = dict(T); sab = set(); c = pasos = 0
    def mira(q):
        nonlocal c
        c += 1; sab.add(q); m = T[q] != W[q]; T[q] = W[q]; return m
    while s != G and pasos < 400:
        memo = {}; muerto = {x for x in range(G) if all(T[x, u] == x for u in range(4))}
        crit = lambda q: q not in sab and critica(T, L, G, s, q, memo)
        vec = lambda q: q not in sab and any(x in muerto for x in L[q])
        if modo == 'margen2': crit = lambda q: q not in sab and floja(T, L, G, q, memo)
        p = camino(T, G, s, crit if modo in ('prima', 'azar', 'margen2') else vec if modo == 'vecino' else lambda q: 0)
        if p is None:                                    # la ley corregida dice que no se puede: comprobar lo mas cercano sin comprobar (igual para todos)
            v = [s]; q = None
            for x in v:
                q = next(((x, u) for u in range(4) if (x, u) not in sab and L[x, u]), None)
                if q: break
                v += [y for y in {T[x, u] for u in range(4)} if y not in v]
            if q is None: return False, c, pasos
            mira(q); continue
        Q = [q for q in p if q not in sab and (modo == 'todo' or modo in ('prima', 'margen2') and crit(q) or modo == 'vecino' and vec(q))]
        if modo == 'azar': m = sum(crit(q) for q in p); p = camino(T, G, s, lambda q: 0); X = [q for q in p if q not in sab]; Q = r.sample(X, min(m, len(X)))
        if any([mira(q) for q in Q]): continue
        for q in p:
            y = W[q]; pasos += 1; sab.add(q); m = T[q] != y; T[q] = y; s = y
            if m: break
    return s == G, c, pasos
if __name__ == '__main__':
    M = int(sys.argv[1]); MO = ('nada', 'azar', 'vecino', 'prima', 'margen2', 'todo'); FI = [(a, b, e) for a, b in (('fosos a la vista', 0.), ('fosos y corrientes', .3)) for e in ('una', .03, .10, .25)]; sem = sys.argv[3] if len(sys.argv) > 3 else '1'
    for nom, corr, eps in [FI[int(sys.argv[2])]] if len(sys.argv) > 2 else FI:
        R = {m: [0, 0, 0] for m in MO}; r = random.Random(f'{nom}{eps}{sem}'); k = 0; dif = [0, 0]
        while k < M:
            T, L, s, G = rejilla(r, corr); W = dict(T)
            if s not in alcanza(T, G): continue
            Q = [q for q in T if L[q]]
            if eps == 'una': Q = [r.choice(camino(T, G, s, lambda q: 0))]
            for q in Q:
                if eps == 'una' or r.random() < eps: W[q] = r.choice(L[q])
            if s not in alcanza(W, G): continue
            k += 1; ok = {}
            for m in MO:
                a = vive(m, T, W, L, s, G, random.Random(k)); ok[m] = a[0]
                for i in range(3): R[m][i] += a[i]
            dif[0] += ok['prima'] and not ok['vecino']; dif[1] += ok['vecino'] and not ok['prima']
        print(f'{nom} mentiras={eps}: ' + ' | '.join(f'{m} {100*R[m][0]/M:.1f} c={R[m][1]/M:.2f} p={R[m][2]/M:.1f}' for m in MO) + f' | solo prima {dif[0]}, solo vecino {dif[1]}', flush=True)
