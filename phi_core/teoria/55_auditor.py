"""55: buscador que aprende, con hucha y auditoria corta. Uso: 55_auditor.py [exhaustivo|adversario|mundoK|programas]"""
import sys, math, random, itertools

class Auditor:
    """Aprende un frente de leyes que ya sirvieron. Modos: 'moneda' (auditoria al azar), 'seguro' (hucha sin auditoria), 'libre' (sin hucha)."""
    def __init__(s, C=50., q=.2, h=40, tope=30, modo='moneda', semilla=0, frente=(), eps=0.):
        s.B, s.q, s.h, s.th, s.tope, s.modo = float(C), q, h, q / h, tope, modo; s.r = random.Random(semilla); s.F = list(frente); s.auditos = 0; s.eps = eps
    def g(s, y): return math.log1p(math.expm1(s.th * y) / s.q) / s.th
    def busca(s, ok, n):
        "ok(i): ejecuta el programa i=1..n de la lista original. Devuelve (hallado, coste)"
        fallos, p, coste, mex = set(), None, 0, 1; tope = math.inf if s.modo == 'libre' else math.floor(s.B - 1)
        for i in s.F:
            if sum(f > mex for f in fallos) + 1 > tope: break
            coste += 1
            if ok(i): p = i; break
            fallos.add(i)
            while mex in fallos: mex += 1
        if p is None:                                   # orden original, saltando lo ya probado
            while mex <= n:
                if mex not in fallos:
                    coste += 1
                    if ok(mex): p = mex; break
                    fallos.add(mex)
                mex += 1
        x = sum(f > mex for f in fallos); s.B += s.eps * mex - x; y = a = 0   # mex <= T0: ese ingreso es seguro
        if p is not None and p > mex and s.modo == 'moneda' and s.r.random() < s.q:
            s.auditos += 1                              # auditoria corta: T0 >= mex + y
            while y < s.h and mex + y != p:
                i = mex + y
                if i not in fallos:
                    a += 1
                    if ok(i): break
                y += 1
            coste += a; s.B += s.g(y) - a
        s.ult = mex, x, a, y
        if p is not None:
            if p in s.F: s.F.remove(p)
            s.F.insert(0, p); del s.F[s.tope:]
        return p, coste

def intercala(F, S, eps, tope=30):
    "referencia clasica: un intento del frente por cada 1/eps del orden original"
    T0, c, k, paso = min(S), 0, 0, round(1 / eps)
    for i in range(1, T0 + 1):
        c += 1
        if i == T0: p = i; break
        if i % paso == 0 and k < len(F):
            c += 1; k += 1
            if F[k - 1] in S: p = F[k - 1]; break
    if p in F: F.remove(p)
    F.insert(0, p); del F[tope:]; return c

def exhaustivo():
    "identidad coste-T0 = x+a-y, a<=y+1, g(y)>=y, hucha>=0 e igualdad de un paso, en todos los casos con n=5"
    n = 5; k = 0
    for S in (set(c) for r in range(1, n + 1) for c in itertools.combinations(range(1, n + 1), r)):
        for m in range(n + 1):
            for F in itertools.permutations(range(1, n + 1), m):
                for C in (0, 2, 3, 6):
                    for h in (1, 2, 5):
                        for q in (.2, 1.):               # q=1: siempre audita; q=.2 con semilla que no audita
                            A = Auditor(C, q, h, frente=F, semilla=0); A.r = random.Random(0); p, c = A.busca(S.__contains__, n); k += 1
                            assert p in S and A.B >= -1e-9
                            mex, x, a, y = A.ult; Y = min(S) - mex; assert Y >= 0 and c - min(S) == x + a - Y and a <= y + 1 <= Y + 1
                            if A.auditos: assert y == min(Y, h)
                            assert abs(A.B - (C - x - a + (A.g(y) if A.auditos else 0))) < 1e-9
    for q in (.05, .2, .5):
        A = Auditor(q=q, h=10)
        for y in range(11): assert abs(q * math.exp(A.th * (A.g(y) - y)) + (1 - q) * math.exp(-A.th * y) - 1) < 1e-9 and A.g(y) >= y - 1e-9
    # teorema 1: en toda busqueda posible (conjunto D probado en cualquier orden, un acierto p) existe mundo con exceso >= x
    for m in range(1, n + 1):
        for D in itertools.combinations(range(1, n + 1), m):
            for p in D:
                f = set(D) - {p}; mex = min(set(range(1, n + 2)) - f); mundo = {p, mex}
                assert not (mundo & f) and len(D) - min(mundo) >= sum(z > mex for z in f)
    print('casos', k, 'sin fallos')

def adversario(vidas=3000, T=400):
    "el rival intenta que la hucha crea en ahorros que no existen y luego la vacia"
    C, q, h, d = 20, .2, 20, .1; lim = C + math.log(1 / d) * h / q
    for nombre in ('siempre trampa', 'cebo y trampa', 'cebo profundo y trampa'):
        mal = 0; med = 0.; peor = -1e9
        for v in range(vidas):
            K = 12; base = 100; A = Auditor(C, q, h, tope=K, semilla=v, frente=range(base, base + K)); ex = 0; mx = 0
            for t in range(T):
                prof = {'siempre trampa': 1, 'cebo y trampa': 3, 'cebo profundo y trampa': h + 1}[nombre]
                falsa = A.B + ex - C                      # credito de mas que tiene la hucha
                S = {A.F[-1], 1} if nombre == 'siempre trampa' or falsa > .9 * (lim - C) else {A.F[0], prof}
                _, c = A.busca(S.__contains__, 200); ex += c - min(S); mx = max(mx, ex)
            mal += mx > lim; med += ex / vidas; peor = max(peor, mx)
        print(f'{nombre}: exceso final medio {med:.1f}; peor maximo {peor:.0f}; limite {lim:.0f}; vidas que lo pasan {mal / vidas:.4f} (permitido {d})')

def mundoK(T=20000, M=1000):
    for K in (5, 20):
        q = .2; h = 2 * K; r = random.Random(1); it = r.sample(range(M + 1, 3 * M), K); X = [r.choice(it) for _ in range(T)]
        C = 10 * K; o = sum(X) / T; print(f'K={K} original {o:.0f}; ideal sin garantia {(K + 1) / 2}; previsto moneda <= {(K + 1) / 2 + q * h:.1f}')
        for modo, eps in (('libre', 0), ('seguro', 0), ('moneda', 0), ('moneda', .01)):
            A = Auditor(C, q, h, tope=K, modo=modo, semilla=2, eps=eps); cs = []
            for x in X: cs.append(A.busca(lambda i: i == x, 3 * M)[1]) if modo != 'seguro' or A.B >= 2 else cs.append(x)
            print(f'  {modo} eps={eps}: media total {sum(cs) / T:.1f}; segunda mitad {sum(cs[T // 2:]) / (T // 2):.1f}; hucha {A.B:.0f}')
        cs = [1 if x == min(it) else x for x in X]; print(f'  seguro de un solo intento (la mas corta, regalada): {sum(cs) / T:.1f}')
        for e in (.1, .5): F = []; print(f'  intercalar eps={e}: {sum(intercala(F, {x}, e, K) for x in X) / T:.1f}')

def ruina(vidas=60, T=600, M=300, K=12):
    "cuantas vidas se quedan sin hucha y no aprenden, segun C, con y sin el 1 %"
    for eps in (0, .01):
        for C in (10, 50, 100, 200):
            m = 0; tot = 0.
            for v in range(vidas):
                r = random.Random(v); it = r.sample(range(M + 1, 3 * M), K); A = Auditor(C, .2, 40, semilla=v, eps=eps); f = 0
                for t in range(T): x = r.choice(it); c = A.busca(lambda i: i == x, 3 * M)[1]; f += c if t >= T - 200 else 0
                m += f / 200 > 100; tot += f / 200 / vidas
            print(f'eps={eps} C={C}: vidas sin aprender {m}/{vidas}; coste medio al final {tot:.1f}')

def programas():
    "lista real de expresiones por tamano; cada tarea da 4 ejemplos, asi que a veces valen varias leyes"
    import numpy as np
    G = np.array(list(itertools.product(range(-3, 4), repeat=2))); x, y = G.T; u = np.ones_like(x); hoja = [x, y, u, 2 * u, 3 * u]; ops = [np.add, np.subtract, np.multiply, np.maximum, np.minimum]
    N1 = [f(a, b) for f in ops for a in hoja for b in hoja]; N2 = [f(a, b) for f in ops for A, B in ((N1, hoja), (hoja, N1)) for a in A for b in B]; V = np.array(hoja + N1 + N2); n = len(V); print('programas', n)
    for semilla in range(8):
        r = np.random.default_rng(semilla); vis = {}; [vis.setdefault(v.tobytes(), i) for i, v in enumerate(V)]; hondas = [i for i in vis.values() if i > 1000]; bajas = [i for i in vis.values() if i < 130]
        fam = r.choice(hondas, 12, False); tareas = [r.choice(fam) for _ in range(1200)] + [r.choice(bajas) for _ in range(1200)]; Ss = []
        for t in tareas: k = r.choice(49, 4, False); Ss.append(set((np.flatnonzero((V[:, k] == V[t, k]).all(1)) + 1).tolist()))
        T0 = np.array([min(S) for S in Ss]); L = [f'original {T0[:1200].mean():.0f}/{T0[1200:].mean():.1f}']
        for modo, eps in (('libre', 0), ('seguro', .01), ('moneda', 0), ('moneda', .01)):
            A = Auditor(50, .2, 40, modo=modo, semilla=semilla, eps=eps); c = np.array([A.busca(S.__contains__, n)[1] for S in Ss]); e = np.cumsum(c - T0)
            L.append(f'{modo} eps={eps} {c[:1200].mean():.0f}/{c[1200:].mean():.1f} exceso max {max(0, e.max())} total {c.sum()}')
        F = []; c = np.array([intercala(F, S, .2) for S in Ss]); L.append(f'intercala.2 {c[:1200].mean():.0f}/{c[1200:].mean():.1f} total {c.sum()}')
        # orden inverso: primero las tareas faciles, donde lo aprendido solo estorba
        R = Ss[1200:] ; Z = T0[1200:]
        for modo in ('libre', 'moneda'):
            A = Auditor(50, .2, 40, modo=modo, semilla=semilla, eps=.01 * (modo == 'moneda')); c = np.array([A.busca(S.__contains__, n)[1] for S in R]); L.append(f'solo faciles {modo}: exceso max {max(0, np.cumsum(c - Z).max())}')
        print(semilla, ' | '.join(L))
if __name__ == '__main__': globals()[sys.argv[1]]()
