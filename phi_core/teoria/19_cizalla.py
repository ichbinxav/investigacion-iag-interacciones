"""Cizalla: descubrir que un mundo de estado visible son varios mundos juntos, aunque la salida sea UN solo simbolo sin estructura, y predecir con los trozos.
Uso: python 19_cizalla.py mundos 0|1 [T...] | control T... | umbral | rotas fraccion..."""
import sys, math, time, itertools as it
import numpy as np
def raiz(p, x):
    while p[x] != x: p[x] = p[p[x]]; x = p[x]
    return x
def cierre(F, n, vis):
    "F = [(o,u,d)]. Menor equivalencia: o~q y u=v en 'vis' => d~e. Devuelve clases y tabla (clase, u en vis) -> clase"
    p = list(range(n)); G = [(o, tuple(u[i] for i in vis), d) for o, u, d in F]
    while True:
        T = {}; c = False
        for o, k, d in G:
            a, b = raiz(p, T.setdefault((raiz(p, o), k), d)), raiz(p, d)
            if a != b: p[a] = b; c = True
        if not c: break
    r = [raiz(p, x) for x in range(n)]; return r, {k: r[d] for k, d in T.items()}
def sana(M, n): return len(set(zip(*[m[1] for m in M]))) == n
def poda(G, n, P, tope, r, vueltas=4):
    "quita pocas casillas para que el corte P sea posible. Devuelve (casillas que quedan, quitadas) o None. Que haya choque solo puede crecer con los datos: el primero se halla por biseccion"
    mejor = None
    for v in range(vueltas):
        H = [G[i] for i in r.permutation(len(G))] if v else list(G); fuera = []; ok = 0
        while len(fuera) <= tope:
            if sana([(B, *cierre(H, n, B)) for B in P], n): break
            a, b = ok, len(H)                                       # H[:a] sano, H[:b] no
            while b - a > 1:
                c = (a + b) // 2
                if sana([(B, *cierre(H[:c], n, B)) for B in P], n): a = c
                else: b = c
            fuera.append(H.pop(a)); ok = a
        if len(fuera) <= tope and (mejor is None or len(fuera) < len(mejor[1])): mejor = (H, fuera)
        if (mejor and not mejor[1]) or (len(fuera) > tope and ok < len(G) / 3): break          # ni un tercio de los datos sin agotar el cupo: no es cosa de excepciones
    return mejor
class Cizalla:
    "aprende(F): F lista de (o,u,d) con o,d hashables. bloques = particion de los mandos; [todos] si no ve corte"
    def __init__(s, minimo=6, rotas=.03): s.min, s.rotas = minimo, rotas      # rotas: fraccion de casillas que puede apartar; 0 = version exacta
    def _monta(s, F, P): return [(B, *cierre(F, len(s.V), B)) for B in P]
    def _sana(s, M): return len(set(zip(*[m[1] for m in M]))) == len(s.V)
    def _forzada(s, M, o, u):
        "la unica etiqueta compatible con lo que dice cada trozo; None si no queda una sola"
        t = [T.get((r[o], tuple(u[i] for i in B))) for B, r, T in M]
        if None in t: return None
        return s._inv(M).get(tuple(t))
    def _inv(s, M):
        k = id(M)
        if s.ci[0] != k: s.ci = (k, {c: i for i, c in enumerate(zip(*[m[1] for m in M]))}, M)
        return s.ci[1]
    def aprende(s, F):
        s.ix = {}; s.V = []; s.ci = (None, None, None)
        for o, _, d in F:
            for x in (o, d):
                if x not in s.ix: s.ix[x] = len(s.V); s.V.append(x)
        G = [(s.ix[o], tuple(u), s.ix[d]) for o, u, d in F]; k = len(F[0][1]); h = len(G) // 2; visto = {(o, u) for o, u, _ in G[:h]}; s.vivos = []; s.votos = {}
        rg = np.random.default_rng(0); tope = int(s.rotas * len(G)); s.quitadas = {}
        for m in range(1, 2 ** (k - 1)):
            S = tuple(i for i in range(k) if m >> i & 1); R = tuple(i for i in range(k) if not m >> i & 1); x = poda(G[:h], len(s.V), (S, R), tope // 2, rg, 3 if tope else 1)
            if x is None: continue                                                       # demasiados choques: refutado
            M = s._monta(x[0], (S, R)); z = [s._forzada(M, o, u) == d for o, u, d in set(G[h:]) if (o, u) not in visto and s._forzada(M, o, u) is not None]; s.votos[S] = sum(z)
            if sum(z) < s.min or len(z) - sum(z) > (.1 * len(z) if tope else 0): continue
            x = poda(G, len(s.V), (S, R), tope, rg, 3 if tope else 1)
            if x is not None: s.vivos.append(S); s.quitadas[S] = x[1]
        at = {}
        for i in range(k): at.setdefault(tuple(i in S for S in s.vivos), []).append(i)
        P = [tuple(b) for b in at.values()]; x = poda(G, len(s.V), P, tope, rg) if len(P) > 1 else (G, [])
        if x is None: S = max(s.vivos, key=s.votos.get); P = [S, tuple(i for i in range(k) if i not in S)]; f = set(s.quitadas[S]); x = ([g for g in G if g not in f], s.quitadas[S])
        s.M = s._monta(x[0], P); s.raras = x[1]
        s.bloques = P; s.tab = {(o, u): d for o, u, d in G}; return s
    def predice(s, o, u):
        i = s.ix.get(o); u = tuple(u)
        if i is None: return None
        z = s.tab.get((i, u)); z = s._forzada(s.M, i, u) if z is None and len(s.M) > 1 else z; return None if z is None else s.V[z]
# ---------------------------------------------------------------- rivales
class Tabla:
    def aprende(s, F): s.T = {(o, u): d for o, u, d in F}; return s
    def predice(s, o, u): return s.T.get((o, u))
class Elige:
    "rival fuerte sencillo: por cada salida (o por el simbolo entero) escoge el mejor subconjunto de {salidas de antes, mandos} por evidencia, y predice la moda; tras el, retrocede"
    def __init__(s, coord): s.coord = coord
    def aprende(s, F):
        X = [(tuple(o) if s.coord else (o,)) + tuple(u) for o, u, _ in F]; Y = [tuple(d) if s.coord else (d,) for *_, d in F]; n = len(X[0]); s.R = []
        for j in range(len(Y[0])):
            y = [d[j] for d in Y]; K = len(set(y)); L = []
            for c in range(n + 1):
                for q in it.combinations(range(n), c):
                    T = {}; 
                    for x, v in zip(X, y): t = T.setdefault(tuple(x[i] for i in q), {}); t[v] = t.get(v, 0) + 1
                    a = .05; e = sum(math.lgamma(a * K) - math.lgamma(a * K + sum(t.values())) + sum(math.lgamma(a + w) - math.lgamma(a) for w in t.values()) for t in T.values()); L.append((e - c * math.log(n), q, T))
            L.sort(key=lambda z: -z[0]); s.R.append(L[:12])
        return s
    def predice(s, o, u):
        x = (tuple(o) if s.coord else (o,)) + tuple(u); r = []
        for L in s.R:
            v = None
            for _, q, T in L:
                t = T.get(tuple(x[i] for i in q))
                if t: v = max(t, key=t.get); break
            r.append(v)
        return tuple(r) if s.coord else r[0]
class Oraculo(Cizalla):
    "sabe de antemano que mandos van juntos"
    def __init__(s, P): super().__init__(); s.P = P
    def aprende(s, F):
        super().aprende(F); G = [(s.ix[o], u, s.ix[d]) for o, u, d in F]; s.M = s._monta(G, s.P); s.bloques = s.P; return s
# ---------------------------------------------------------------- mundos
class Mundo:
    "k maquinas al azar, cada una con sus mandos (repartidos al azar). La salida es el simbolo q[estados], con q una baraja: no hay coordenadas que mirar"
    def __init__(s, sem, n=(5, 5), por=2, v=3, junto=False, raras=0):
        r = s.r = np.random.default_rng([19, sem]); k = len(n); s.n, s.v, s.p = n, v, k * por; o = r.permutation(s.p); s.P = [tuple(sorted(int(i) for i in o[j * por:(j + 1) * por])) for j in range(k)]; N = int(np.prod(n)); s.q = [int(x) for x in r.permutation(N)]; s.junto = junto
        s.T = [{(e,) + c: int(r.integers(n[j])) for e in range(n[j]) for c in it.product(range(v), repeat=por)} for j in range(k)]; s.N = N; s.J = {}; s.raras = raras; s.des = {self_: i for i, self_ in enumerate(s.q)}
    def cod(s, e): i = 0; [i := i * m + x for x, m in zip(e, s.n)]; return s.q[i]
    def dec(s, o):
        i = s.des[o]; e = []
        for m in reversed(s.n): e.append(i % m); i //= m
        return e[::-1]
    def paso(s, o, u):
        if s.junto or s.raras:
            if (o, u) not in s.J: s.J[o, u] = int(s.r.integers(s.N)) if s.junto or s.r.random() < s.raras else None
            if s.J[o, u] is not None: return s.J[o, u]
        e = s.dec(o); return s.cod([T[(x,) + tuple(u[i] for i in B)] for T, x, B in zip(s.T, e, s.P)])
    def camina(s, m, r, largo=12):
        F = []; o = s.q[0]
        for t in range(m):
            if t % largo == 0: o = s.q[0]
            u = tuple(int(x) for x in r.integers(0, s.v, s.p)); d = s.paso(o, u); F.append((o, u, d)); o = d
        return F
def prueba(M, F, G, A, coord=False):
    f = (lambda F: [(tuple(M.dec(o)), u, tuple(M.dec(d))) for o, u, d in F]) if coord else (lambda F: F)
    A.aprende(f(F)); return np.mean([A.predice(o, u) == d for o, u, d in f(G)])
def mundos():
    for tit, kw, Ts in (('2 mundos de 5 estados, 4 mandos de 3 valores: casillas juntas 2025, separadas 45+45', dict(n=(5, 5), por=2, v=3), (60, 120, 200, 300, 500, 1000)), ('3 mundos de 3 estados, 6 mandos de 2 valores: casillas juntas 1728, separadas 12+12+12', dict(n=(3, 3, 3), por=2, v=2), (40, 80, 120, 200, 400)))[int(sys.argv[2]):int(sys.argv[2]) + 1]:
        Ts = tuple(map(int, sys.argv[3:])) or Ts; print(tit); print('  T   | tabla  elige   cizalla  oraculo | corte exacto  corte falso | elige viendo coordenadas'); NS = 12
        for T in Ts:
            R = []
            for sem in range(NS):
                M = Mundo(sem, **kw); F = M.camina(T, np.random.default_rng([1, sem])); G = M.camina(300, np.random.default_rng([2, sem])); c = Cizalla(); a = [prueba(M, F, G, Tabla()), prueba(M, F, G, Elige(False)) if kw['v'] == 3 or T <= 200 else np.nan, prueba(M, F, G, c), prueba(M, F, G, Oraculo(M.P))]
                b = sorted(c.bloques); fino = b == sorted(M.P); falso = any(not any(set(x) <= set(y) for y in b) for x in M.P); a += [fino, falso, prueba(M, F, G, Elige(True), True) if T <= 300 and kw['v'] == 3 else np.nan]; R.append(a)
            m = np.mean(R, 0); print(f'{T:5d} | {m[0]:.3f}  {m[1]:.3f}   {m[2]:.3f}    {m[3]:.3f}   |    {m[4]:.2f}         {m[5]:.2f}     | {m[6]:.3f}', flush=True)
def control():
    for tit, kw in (('no partido (tabla al azar entera)', dict(junto=True)), ('partido salvo 1% de casillas raras', dict(raras=.01)), ('partido salvo 0,1%', dict(raras=.001))):
        for T in map(int, sys.argv[2:]):
            R = []
            for sem in range(12):
                M = Mundo(100 + sem, **kw); F = M.camina(T, np.random.default_rng([1, sem])); G = M.camina(300, np.random.default_rng([2, sem])); c = Cizalla(); R.append([prueba(M, F, G, Tabla()), prueba(M, F, G, c), len(c.bloques) > 1, np.mean([c.predice(o, u) not in (None, d) for o, u, d in G])])
            print(f'{tit:36s} T={T:4d} tabla {np.mean(R,0)[0]:.3f} cizalla {np.mean(R,0)[1]:.3f} dice corte {np.mean(R,0)[2]:.2f} predicciones falsas {np.mean(R,0)[3]:.3f}', flush=True)
def umbral():
    "T50: primera T con acierto >= 0,5 (mediana de 9 mundos), frente a N*raiz(2m) y a la tabla (ln 2 * casillas)"
    for n, por, v in (((3, 3), 2, 3), ((5, 5), 2, 2), ((5, 5), 2, 3), ((5, 5), 2, 4), ((8, 8), 2, 3), ((5, 10), 2, 3), ((12, 12), 2, 3)):
        R = []
        for sem in range(9):
            M = Mundo(300 + sem, n=n, por=por, v=v); F = M.camina(4000, np.random.default_rng([1, sem])); G = M.camina(200, np.random.default_rng([2, sem])); T = 20
            while T < 4000 and prueba(M, F[:T], G, Cizalla(rotas=0)) < .5: T = int(T * 1.15) + 1
            R.append(T)
        m = v ** por; N = round(np.mean([len({o for o, *_ in Mundo(300 + z, n=n, por=por, v=v).camina(4000, np.random.default_rng([1, z]))}) for z in range(9)])); t = float(np.median(R)); print(f'estados {n} (visitados {N}) m={m:2d}: T50 cizalla {t:5.0f} | N raiz(2m) = {N * math.sqrt(2 * m):5.0f}, cociente {t / (N * math.sqrt(2 * m)):.2f} | tabla: ln2*casillas = {.693 * N * m * m:6.0f}, veces menos {.693 * N * m * m / t:5.1f}', flush=True)
def rotas():
    "excepciones raras: version exacta contra version con apartado"
    for q, T in [(a, b) for a in map(float, sys.argv[2:]) for b in (150, 300, 800)]:
        if 1:
            R = []
            for sem in range(6):
                M = Mundo(100 + sem, raras=q); F = M.camina(T, np.random.default_rng([1, sem])); G = M.camina(300, np.random.default_rng([2, sem])); a, b = Cizalla(rotas=0), Cizalla(); R.append([prueba(M, F, G, Tabla()), prueba(M, F, G, a), prueba(M, F, G, b), len(b.bloques) > 1, np.mean([b.predice(o, u) not in (None, d) for o, u, d in G])])
            m = np.mean(R, 0); print(f'casillas raras {q:5.3f} T={T:4d} | tabla {m[0]:.3f} exacta {m[1]:.3f} con apartado {m[2]:.3f} | ve corte {m[3]:.2f} falsas {m[4]:.3f}', flush=True)
if __name__ == '__main__': t = time.process_time(); globals()[sys.argv[1]](); print('cpu', round(time.process_time() - t, 1))
