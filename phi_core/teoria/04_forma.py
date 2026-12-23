"""Forma del error = que reescrituras del pasado NO lo cambian. La pieza que falta = historias / esas reescrituras."""
import math, itertools, time
from collections import defaultdict
# palabras = cadenas 'abc..'; regla = (izquierda, derecha), derecha menor en orden (longitud, alfabetico)
def _men(x, y): return (len(x), x) < (len(y), y)
class Cociente:
    "forma normal incremental; completa las reglas (Knuth-Bendix con tope). Si el tope corta, une de menos, nunca de mas"
    def __init__(s, reglas, topes=(40, 6)):
        s.R = {}; s.m = {}; cola = list(reglas); n = 0
        while cola and n < 400:
            n += 1; l, r = (s.nf(x) for x in cola.pop(0))
            if l == r: continue
            if _men(l, r): l, r = r, l
            if len(s.R) >= topes[0] or len(l) > topes[1]: continue
            fuera = [k for k in s.R if l in k]; cola += [(k, s.R.pop(k)) for k in fuera]; s.R[l] = r; s.m = {}
            for k, v in list(s.R.items()):
                for (x, xr), (y, yr) in (((l, r), (k, v)), ((k, v), (l, r))):
                    cola += [(xr + y[i:], x[:-i] + yr) for i in range(1, min(len(x), len(y)) + 1) if x[-i:] == y[:i]]
        s.m = {}; s.lon = sorted({len(k) for k in s.R})
    def pon(s, w, c):
        k = (w, c)
        if k in s.m: return s.m[k]
        s.m[k] = r = s.nf(w + c); return r
    def nf(s, w):
        out = ''; pend = list(reversed(w)); L = sorted({len(k) for k in s.R})
        while pend:
            out += pend.pop()
            for n in L:
                if out[-n:] in s.R and len(out) >= n: d = s.R[out[-n:]]; out = out[:-n]; pend += reversed(d); break
        return out
def candidatas(A):
    "movimientos: nombre -> reglas. Los macros son solo conjuntos de reglas"
    C = {}
    for a in A:
        C[f'{a} no cuenta'] = [(a, '')]; C[f'{a} repetida = una'] = [(a * 2, a)]; C[f'{a} dos veces = nada'] = [(a * 2, '')]
        C[f'{a} tres veces = nada'] = [(a * 3, '')]; C[f'{a} satura en 2'] = [(a * 3, a * 2)]; C[f'{a} borra el pasado'] = [(b + a, a) for b in A]
    for a, b in itertools.combinations(A, 2): C[f'{a}{b} conmutan'] = [(b + a, a + b)]; C[f'{a} y {b} hacen lo mismo'] = [(b, a)]
    for a, b in itertools.permutations(A, 2): C[f'{b} anula la {a} anterior'] = [(a + b, b)]
    C['orden da igual'] = [(b + a, a + b) for a, b in itertools.combinations(A, 2)]; C['solo el tiempo'] = [(b, A[0]) for b in A[1:]]
    C['el pasado no cuenta'] = [(a, '') for a in A]
    for k in (1, 2, 3): C[f'ventana {k}'] = [(x + ''.join(w), ''.join(w)) for x in A for w in itertools.product(A, repeat=k)]
    return C
def firma(q, A):
    "todas las reescrituras que se cumplen en el cociente, no solo las elegidas: es lo que se lee como diagnostico"
    return {n for n, R in candidatas(A).items() if all(q.nf(l) == q.nf(r) for l, r in R)}
def firma_real(T, S, A):
    "la firma exacta de una maquina conocida (teorema 3): solo para examinar"
    I = {a: i for i, a in enumerate(A)}; n = len(T); v = {0}; p = [0]
    while p:
        for x in T[p.pop()]:
            if int(x) not in v: v.add(int(x)); p.append(int(x))
    c = [tuple(int(x) for x in S[z]) for z in range(n)]
    for _ in range(n):
        k = [(c[z],) + tuple(c[int(x)] for x in T[z]) for z in range(n)]; ids = {x: i for i, x in enumerate(dict.fromkeys(k))}; c = [ids[x] for x in k]
    def va(z, w):
        for a in w: z = int(T[z][I[a]])
        return c[z]
    return {n_ for n_, R in candidatas(A).items() if all(va(z, l) == va(z, r) for z in v for l, r in R)}
AL = .15
def E0(b): return next((o for c in b.values() for o in c), 0)
def dm(c, K):
    n = sum(c); return math.lgamma(AL * K) - math.lgamma(AL * K + n) + sum(math.lgamma(AL + x) - math.lgamma(AL) for x in c if x)
def puntua(tab, K): return sum(dm(v.values(), K) for v in tab.values())
class Tabla:
    "predictor comun a todos los rivales: (estado, u) -> error, con respaldo en u"
    def __init__(s, avanza, z0, E, K):
        s.av, s.z0, s.K = avanza, z0, K; s.t = defaultdict(lambda: defaultdict(int)); s.b = defaultdict(lambda: defaultdict(int))
        for e in E:
            z = z0
            for u, o in e: s.t[z, u][o] += 1; s.b[u][o] += 1; z = avanza(z, u)
        s.sc = puntua(s.t, K)
    def pred(s, z, u):
        c = s.t.get((z, u)) or s.b.get(u) or {E0(s.b): 1}; b = s.b.get(u, {}); return max(c, key=lambda x: (c[x], b.get(x, 0)))
def forma(E, A, K, haz=3, vueltas=9, seg=1e9):
    "busca el conjunto de reescrituras que mejor explica los errores (verosimilitud marginal - bits)"
    C = candidatas(A); pen = math.log(len(C)); memo = {}; t0 = time.time()
    def val(S):
        if S not in memo:
            q = Cociente([r for n in S for r in C[n]]); t = Tabla(q.pon, '', E, K); memo[S] = (t.sc - pen * len(S), t, q)
        return memo[S]
    B = [frozenset()]; mejor = B[0]
    for _ in range(vueltas):
        if time.time() - t0 > seg: break
        N = {S | {n} for S in B for n in C if n not in S}; B = sorted(N, key=lambda S: -val(S)[0])[:haz]
        if val(B[0])[0] > val(mejor)[0] + 1e-9: mejor = B[0]
        elif _ > 2: break
    return mejor, val(mejor)[1], val(mejor)[0]
def menu(E, A, K):
    "rival 1: lista fija de piezas corrientes, elegida con la misma nota"
    I = {a: i for i, a in enumerate(A)}
    def cnt(m): return lambda z, u: tuple(((x + (i == I[u])) % m if m else x + (i == I[u])) for i, x in enumerate(z))
    P = [(f'ventana {k}', (lambda k: lambda z, u: (z + u)[-k:] if k else '')(k), '') for k in range(5)]
    P += [(f'cuentas mod {m}', cnt(m), (0,) * len(A)) for m in (0, 2, 3)] + [('vistas', lambda z, u: z | {u}, frozenset())]
    P += [(f'reloj mod {m}', (lambda m: lambda z, u: (z + 1) % m)(m), 0) for m in (2, 3, 4, 10**6)]
    for a in A: P += [(f'cuenta {a} mod {m}', (lambda a, m: lambda z, u: (z + (u == a)) % m)(a, m), 0) for m in (2, 3)] + [(f'desde {a}', (lambda a: lambda z, u: u if u == a else (z + u))(a), '')]
    T = [(t.sc, n, t) for n, f, z in P for t in [Tabla(f, z, E, K)]]; b = max(T, key=lambda x: x[0]); return b[1], b[2], b[0]
def fusion(E, A, K):
    "rival 2 (fuerte): fusion de estados rojo-azul sobre el arbol de historias, misma nota"
    hijo = [{}]; cu = [defaultdict(lambda: defaultdict(int))]
    for e in E:
        z = 0
        for u, o in e:
            cu[z][u][o] += 1
            if u not in hijo[z]: hijo[z][u] = len(hijo); hijo.append({}); cu.append(defaultdict(lambda: defaultdict(int)))
            z = hijo[z][u]
    H = {i: dict(h) for i, h in enumerate(hijo)}; Q = {i: {u: dict(c) for u, c in x.items()} for i, x in enumerate(cu)}
    def une(a, b):
        "pliega b (raiz de un arbol) en a; devuelve ganancia y cambios"
        nH, nQ, g, muertos, pila = {}, {}, 0., set(), [(a, b)]
        while pila:
            x, y = pila.pop(); hx = nH.setdefault(x, dict(H[x])); qx = nQ.setdefault(x, {u: dict(c) for u, c in Q[x].items()}); muertos.add(y)
            for u, c in Q[y].items():
                d = qx.get(u, {}); s = dict(d)
                for o, n in c.items(): s[o] = s.get(o, 0) + n
                g += dm(s.values(), K) - dm(d.values(), K) - dm(c.values(), K); qx[u] = s
            for u, h in H[y].items():
                if u in hx: pila.append((hx[u], h))
                else: hx[u] = h
        return g, nH, nQ, muertos
    rojo = [0]; tot = 0
    while True:
        azul = [(r, u, h) for r in rojo for u, h in H[r].items() if h not in rojo]
        if not azul: break
        r, u, h = max(azul, key=lambda x: sum(sum(c.values()) for c in Q[x[2]].values())); op = []
        for t in rojo:
            v = H[r][u]; H[r][u] = t; op.append((*une(t, h), t)); H[r][u] = v
        g, nH, nQ, mu, t = max(op, key=lambda x: x[0])
        if g + math.log(len(rojo) + 1) > 0: H[r][u] = t; H.update(nH); Q.update(nQ)
        else: rojo.append(h)
    t = Tabla(lambda z, u: H[z].get(u, 0), 0, E, K); return f'{len(rojo)} estados', t, t.sc
def remata(E, A, K, t):
    "fusion de estados que empieza en el cociente de la forma, no en el arbol: las reglas acortan, la fusion acaba"
    H, Q, orden = {}, {}, [t.z0]
    for e in E:
        z = t.z0
        for u, o in e:
            c = Q.setdefault(z, {}).setdefault(u, {}); c[o] = c.get(o, 0) + 1; y = t.av(z, u); H.setdefault(z, {})[u] = y; Q.setdefault(y, {}); H.setdefault(y, {}); z = y
    i = 0; visto = {t.z0}
    while i < len(orden):
        for y in H[orden[i]].values():
            if y not in visto: visto.add(y); orden.append(y)
        i += 1
    pa = {}
    def rep(x, n):
        while x in n or x in pa: x = n[x] if x in n else pa[x]
        return x
    def une(a, b):
        n, nH, nQ, g, pila = {}, {}, {}, 0., [(a, b)]
        while pila:
            x, y = (rep(v, n) for v in pila.pop())
            if x == y: continue
            n[y] = x; hx, qx = dict(nH.get(x, H[x])), dict(nQ.get(x, Q[x]))
            for u, c in nQ.get(y, Q[y]).items():
                d = qx.get(u, {}); s = {o: d.get(o, 0) + c.get(o, 0) for o in d.keys() | c.keys()}
                g += dm(s.values(), K) - dm(d.values(), K) - dm(c.values(), K); qx[u] = s
            for u, h in nH.get(y, H[y]).items():
                if u in hx: pila.append((hx[u], h))
                else: hx[u] = h
            nH[x], nQ[x] = hx, qx
        return g, n, nH, nQ
    rojo = []
    for b in orden:
        b = rep(b, {}); rojo = list(dict.fromkeys(rep(x, {}) for x in rojo))
        if b in rojo: continue
        op = max((une(a, b) for a in rojo), key=lambda x: x[0], default=None)
        if op and op[0] + math.log(len(rojo) + 1) > 0: pa.update(op[1]); H.update(op[2]); Q.update(op[3])
        else: rojo.append(b)
    r = Tabla(lambda z, u: rep(H[z].get(u, t.z0), {}), rep(t.z0, {}), E, K); return f'{len(rojo)} estados', r, r.sc
def firma_de(t, A):
    "firma leida de cualquier predictor ya aprendido (contextos: estados vistos y sufijos <= 2; solo casillas con datos)"
    Z = {z for z, _ in t.t}; S = [''.join(w) for n in range(3) for w in itertools.product(A, repeat=n)]
    def va(z, w):
        for a in w: z = t.av(z, a)
        return z
    def igual(x, y): return x == y or all(t.pred(p, u) == t.pred(q, u) for s in S for p, q in [(va(x, s), va(y, s))] for u in A if (p, u) in t.t and (q, u) in t.t)
    return {n for n, R in candidatas(A).items() if all(igual(va(z, l), va(z, r)) for z in Z for l, r in R)}
