"""Comprobacion por ordenador de los teoremas de 19.md (cizalla). Uso: python 19_exhaustivo.py [cifras de 1 a 6]"""
import sys, itertools as it, random
def raiz(p, x):
    while p[x] != x: p[x] = p[p[x]]; x = p[x]
    return x
def rho(D, n, vis):
    "menor equivalencia con: o~q y u=v en los mandos 'vis' => destino(o,u)~destino(q,v). D = {(o,u):destino}, puede ser parcial"
    p = list(range(n)); F = [(o, tuple(u[i] for i in vis), d) for (o, u), d in D.items()]
    while True:
        T = {}; c = False
        for o, k, d in F:
            a, b = raiz(p, T.setdefault((raiz(p, o), k), d)), raiz(p, d)
            if a != b: p[a] = b; c = True
        if not c: return tuple(raiz(p, x) for x in range(n))
def cruza(a, b): return len(set(zip(a, b))) == len(a)          # el corte de las dos equivalencias es la identidad
def valida(D, n, S, k): return cruza(rho(D, n, S), rho(D, n, [i for i in range(k) if i not in S]))
def particiones(n):
    def f(i, m, c):
        if i == n: yield tuple(c); return
        for x in range(m + 1): yield from f(i + 1, max(m, x + 1), c + [x])
    yield from f(0, 0, [])
def fuerza(D, n, U):
    "definicion directa, sin cierre: hay dos particiones a,b de los estados, a movida solo por u[0] y b solo por u[1], con corte identidad?"
    P = list(particiones(n))
    def buena(a, i):
        T = {}
        return all(T.setdefault((a[o], u[i]), a[D[o, u]]) == a[D[o, u]] for o in range(n) for u in U)
    A = [a for a in P if buena(a, 0)]; B = [b for b in P if buena(b, 1)]
    return any(cruza(a, b) for a in A for b in B)
def t1():
    U = list(it.product((0, 1), repeat=2)); r = random.Random(1)
    for n in (2, 3, 4):
        C = [(o, u) for o in range(n) for u in U]; tot = n ** len(C); todas = tot < 3e4
        G = it.product(range(n), repeat=len(C)) if todas else ([r.randrange(n) for _ in C] if n == 3 or i % 2 else plantada(r, U) for i in range(4000 if n == 3 else 800)); m = si = mal = 0
        for v in G: D = dict(zip(C, v)); a = valida(D, n, (0,), 2); mal += a != fuerza(D, n, U); m += 1; si += a
        print(f'T1 n={n}: {m} maquinas ({"todas" if todas else "muestra"}), partidas {si}, desacuerdos con la definicion {mal}', flush=True)
def plantada(r, U):
    a = {(s, x): r.randrange(2) for s in (0, 1) for x in (0, 1)}; b = {(s, x): r.randrange(2) for s in (0, 1) for x in (0, 1)}; q = list(range(4)); r.shuffle(q); f = {q[i]: (i // 2, i % 2) for i in range(4)}
    return [q[2 * a[f[o][0], u[0]] + b[f[o][1], u[1]]] for o in range(4) for u in U]
def t2():
    "algebra de cortes: si S y T parten el mundo, lo parte tambien su interseccion? 3 mandos binarios"
    U = list(it.product((0, 1), repeat=3)); W = [(0,), (1,), (2,)]
    def mira(D, n): v = [valida(D, n, S, 3) for S in W]; return v, sum(v) == 2       # {0} y {1} validos => {0,1}=comp{2} deberia serlo
    m = malos = 0; ej = None
    for v in it.product(range(4), repeat=8):                                             # n=2: todas las maquinas (2 estados, 8 letras)
        D = {(o, u): v[i] >> o & 1 for i, u in enumerate(U) for o in (0, 1)}; a, b = mira(D, 2); m += 1; malos += b
        if b and ej is None: ej = (a, D)
    print(f'T2 n=2: {m} maquinas (todas), con dos cortes validos y el tercero no: {malos}', ej, flush=True)
    m = malos = conreloj = 0; ej = None
    for w in it.product(range(4), repeat=6):                                             # n=4 afines sobre F2: estado -> A estado + B u + c
        a1, a2, b1, b2, b3, c = w; D = {(o, u): (a1 * (o & 1)) ^ (a2 * (o >> 1)) ^ (b1 * u[0]) ^ (b2 * u[1]) ^ (b3 * u[2]) ^ c for o in range(4) for u in U}; a, b = mira(D, 4); m += 1; malos += b
        if b:
            rl = len(set(rho(D, 4, ()))) > 1; conreloj += rl
            if ej is None or (not rl): ej = (a, w, rl)
    print(f'T2 n=4 afines: {m} (todas), fallos {malos}, de ellos con reloj propio {conreloj}', ej, flush=True)
def t5():
    "busca fallo del algebra de cortes en maquinas cualesquiera: maquinas partidas de dos formas, no alcanzables del todo o con reloj, 3 mandos"
    r = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 5); U = list(it.product((0, 1), repeat=3)); m = dos = malos = 0; ej = None; import time; t = time.time()
    while time.time() - t < 45 and malos < 20:
        na, nb = r.choice([(2, 2), (2, 3), (3, 2), (3, 3), (2, 4)]); est = [r.choice(['azar', 'mando', 'poco']) for _ in 'ab']
        def fac(n, k, e):
            T = {}
            for s in range(n):
                base = r.randrange(n)
                for c in it.product((0, 1), repeat=k): T[s, c] = r.randrange(n) if e == 'azar' or (e == 'poco' and r.random() < .3) else base
            return T
        a, b = fac(na, 1, est[0]), fac(nb, 2, est[1]); Q = {(r.randrange(na), r.randrange(nb)) for _ in range(r.choice((1, 1, 2, 3)))}; P = list(Q)
        while P:
            x, y = P.pop()
            for u in U:
                z = (a[x, u[:1]], b[y, u[1:]])
                if z not in Q: Q.add(z); P.append(z)
        q = {z: i for i, z in enumerate(Q)}; n = len(q); m += 1
        if n < 3: continue
        D = {(q[x, y], u): q[a[x, u[:1]], b[y, u[1:]]] for x, y in Q for u in U}
        for S, T, V in (((0,), (1,), (2,)), ((0,), (2,), (1,))):
            if valida(D, n, S, 3) and valida(D, n, T, 3):
                dos += 1
                if not valida(D, n, V, 3):
                    malos += 1
                    if ej is None or n < ej[0]: ej = (n, S, T, len(set(rho(D, n, ()))) > 1, D)
    print(f'T5 maquinas partidas al azar: {m}; con dos cortes validos {dos}; el tercero falla {malos}', ej)
def t6():
    "contraejemplo construido a mano: 10 estados, mandos 0,1,2; {0,1}|{2} y {0,2}|{1} valen, pero {0}|{1,2} no"
    o, p, q, s, r = range(5); par = {5: (o, p, 1), 6: (p, q, 2), 7: (q, s, 1), 8: (s, r, 2), 9: (o, r, 0)}; U = list(it.product((0, 1), repeat=3))
    D = {(e, u): 5 if e < 5 else par[e][u[par[e][2]]] for e in range(10) for u in U}
    print('T6 cortes que valen:', {S: valida(D, 10, S, 3) for S in ((0, 1), (0, 2), (0,))})
def t3():
    "funciones sin estado: 2x2x2 casillas, todas las formas de repetir etiquetas (Bell(8)=4140)"
    U = list(it.product((0, 1), repeat=3)); m = malos = ciegos = 0; ej = None; cuenta = {}
    def corte(F, S):
        n = max(F.values()) + 1; q = []
        for V in (S, [i for i in range(3) if i not in S]):
            p = list(range(n)); T = {}
            for u, o in F.items():
                a, b = raiz(p, T.setdefault(tuple(u[i] for i in V), o)), raiz(p, o); p[a] = b
            q.append([raiz(p, x) for x in range(n)])
        return cruza(*q)
    for c in particiones(8):
        F = dict(zip(U, c)); v = [corte(F, (i,)) for i in range(3)]; m += 1; malos += sum(v) == 2; cuenta[sum(v)] = cuenta.get(sum(v), 0) + 1
        def cara(i, z):                                                                  # la cara de dos mandos, con el tercero quieto, se parte?
            G = {}; j, k = [x for x in range(3) if x != i]
            for u, o in F.items():
                if u[i] == z: G[u[j], u[k]] = o
            a = lambda x, y: G[x, y]
            def eq(p): 
                q = {}; 
                for (x, y), o in G.items(): q.setdefault((x, y)[p], set()).add(o)
                return q
            cl = []
            for p in (0, 1):
                L = list(eq(p).values()); L = [L[0] | L[1]] if L[0] & L[1] else L; cl.append(L)
            return all(len(x & y) <= 1 for x in cl[0] for y in cl[1])
        if all(cara(i, z) for i in range(3) for z in (0, 1)) and sum(v) == 0: ciegos += 1; ej = ej or c
    print(f'T3 sin estado: {m} funciones (todas), dos cortes validos y el tercero no: {malos}; reparto por numero de cortes {cuenta}'); print(f'   todas las caras de dos mandos se parten y el mundo no: {ciegos}, ejemplo {ej}')
def t4():
    "datos parciales: un corte verdadero no se descarta nunca, y toda prediccion forzada es cierta"
    r = random.Random(4); U = list(it.product(range(2), repeat=4)); des = err = pred = 0; N = 1500
    for _ in range(N):
        n1, n2 = r.choice([(2, 2), (2, 3), (3, 3), (4, 2)]); a = {(s, x, y): r.randrange(n1) for s in range(n1) for x in (0, 1) for y in (0, 1)}; b = {(s, x, y): r.randrange(n2) for s in range(n2) for x in (0, 1) for y in (0, 1)}
        q = list(range(n1 * n2)); r.shuffle(q); f = {q[i]: divmod(i, n2) for i in range(n1 * n2)}; paso = lambda o, u: q[a[f[o][0], u[0], u[1]] * n2 + b[f[o][1], u[2], u[3]]]
        C = [(o, u) for o in range(n1 * n2) for u in U]; D = {c: paso(*c) for c in r.sample(C, r.randrange(1, len(C)))}; x, y = rho(D, n1 * n2, (0, 1)), rho(D, n1 * n2, (2, 3)); des += not cruza(x, y)
        X = {(x[o], u[:2]): x[d] for (o, u), d in D.items()}; Y = {(y[o], u[2:]): y[d] for (o, u), d in D.items()}; inv = {(x[o], y[o]): o for o in range(n1 * n2)}
        for o, u in C:
            if (o, u) not in D:
                z = inv.get((X.get((x[o], u[:2])), Y.get((y[o], u[2:]))))
                if z is not None: pred += 1; err += z != paso(o, u)
    print(f'T4: {N} mundos con datos parciales; cortes verdaderos descartados {des}; predicciones forzadas sobre casillas no vistas {pred}, falsas {err}')
if __name__ == '__main__':
    for x in (sys.argv[1] if len(sys.argv) > 1 else '123456'): globals()['t' + x]()
