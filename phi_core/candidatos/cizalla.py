"""Cizalla (idea 19) como pieza opcional de PHI CORE: LENGUAJES = [Partido()].
Descubre que un mundo de estado visible son varios mundos independientes juntos (cada uno movido por unos mandos), aunque la
salida sea un simbolo sin estructura o varias salidas mezcladas, y predice casillas nunca vistas juntando lo que dice cada trozo.
No depende de ningun otro archivo. Limites conocidos (nota 19 y refutacion 5): pide estado visible, salidas enteras que se
repitan, al menos 2 mandos enteros, y casi nada de ruido.
Mundos propios de prueba (no son los del examen):  python cizalla.py tipo n semilla brazo   (brazo 0 = maquina sola, 1 = con cizalla)"""
import math, time
import numpy as np
def _raiz(p, x):
    while p[x] != x: p[x] = p[p[x]]; x = p[x]
    return x
def _cierre(G, n, vis):
    "G = [(o,u,d)] con o,d indices. Menor equivalencia: o~q y u=v en los mandos 'vis' => d~e. Devuelve clases y tabla (clase, u en vis) -> clase"
    p = list(range(n)); H = [(o, tuple(u[i] for i in vis), d) for o, u, d in G]
    while True:
        T = {}; c = False
        for o, k, d in H:
            a, b = _raiz(p, T.setdefault((_raiz(p, o), k), d)), _raiz(p, d)
            if a != b: p[a] = b; c = True
        if not c: break
    r = [_raiz(p, x) for x in range(n)]; return r, {k: r[d] for k, d in T.items()}
def _monta(G, n, P): return [(B, *_cierre(G, n, B)) for B in P]
def _sana(M, n): return len(set(zip(*[m[1] for m in M]))) == n
class _Tarde(Exception): pass
def _poda(G, n, P, tope, r, vueltas, fin):
    "quita como mucho 'tope' casillas para que la particion P sea posible. Devuelve (quedan, quitadas) o None. El primer choque se halla por biseccion"
    mejor = None
    for v in range(vueltas):
        H = [G[i] for i in r.permutation(len(G))] if v else list(G); fuera = []; ok = 0
        while len(fuera) <= tope:
            if time.process_time() > fin: raise _Tarde()
            if _sana(_monta(H, n, P), n): break
            a, b = ok, len(H)
            while b - a > 1:
                c = (a + b) // 2
                if _sana(_monta(H[:c], n, P), n): a = c
                else: b = c
            if not fuera and not v and tope and a < max(30, len(G) // 5): return None      # choca enseguida: no es cosa de excepciones
            fuera.append(H.pop(a)); ok = a
        if len(fuera) <= tope and (mejor is None or len(fuera) < len(mejor[1])): mejor = (H, fuera)
        if (mejor and not mejor[1]) or (len(fuera) > tope and ok < len(G) / 3): break
    return mejor
class Cizalla:
    "aprende(G, n, k, fin): G lista de (o,u,d) con indices, n etiquetas, k mandos. bloques = particion de los mandos; uno solo si no ve corte"
    def __init__(s, minimo=6, rotas=.03): s.min, s.rotas = minimo, rotas
    def _forzada(s, M, inv, o, u):
        t = [T.get((r[o], tuple(u[i] for i in B))) for B, r, T in M]
        return None if None in t else inv.get(tuple(t))
    def _vota(s, M, G, h, visto):
        inv = {c: i for i, c in enumerate(zip(*[m[1] for m in M]))}; z = []
        for o, u, d in set(G[h:]):
            if (o, u) not in visto:
                f = s._forzada(M, inv, o, u)
                if f is not None: z.append(f == d)
        return sum(z), len(z)
    def _cortes(s, G, n, k, h, visto, tope, fin):
        rg = np.random.default_rng(0); vivos = []; votos = {}; quit = {}
        for m in range(1, 2 ** (k - 1)):
            S = tuple(i for i in range(k) if m >> i & 1); R = tuple(i for i in range(k) if not m >> i & 1)
            try:
                x = _poda(G[:h], n, (S, R), tope // 2, rg, 2 if tope else 1, fin)
                if x is None: continue
                a, t = s._vota(_monta(x[0], n, (S, R)), G, h, visto); votos[S] = (a, t)
                if a < s.min or t - a > (.1 * t if tope else 0): continue
                x = _poda(G, n, (S, R), tope, rg, 2 if tope else 1, fin)
            except _Tarde: break
            if x is not None: vivos.append(S); quit[S] = x[1]
        return vivos, votos, quit
    def aprende(s, G, n, k, fin):
        h = len(G) // 2; visto = {(o, u) for o, u, _ in G[:h]}; s.bloques = [tuple(range(k))]; s.M = None; s.raras = []; s.voto = (0, 0)
        vivos, votos, quit = s._cortes(G, n, k, h, visto, 0, fin); tope = 0                   # primero la version exacta, que es barata y no corta mal
        if not vivos and s.rotas and time.process_time() < fin:
            tope = int(s.rotas * len(G))
            if tope: vivos, votos, quit = s._cortes(G, n, k, h, visto, tope, min(fin, time.process_time() + .35))
        if not vivos: return s
        at = {}
        for i in range(k): at.setdefault(tuple(i in S for S in vivos), []).append(i)
        P = [tuple(b) for b in at.values()]; x = None; rg = np.random.default_rng(1)
        try:
            x = _poda(G, n, P, tope, rg, 2 if tope else 1, fin + .1) if len(P) > 1 else None
            if x is not None:                                                                # los cortes no siempre se cruzan (T6): se vuelve a comprobar el cruce
                y = _poda(G[:h], n, P, tope // 2, rg, 1, fin + .1); v = s._vota(_monta(y[0], n, P), G, h, visto) if y is not None else (0, 1)
                if v[0] < s.min or v[1] - v[0] > (.1 * v[1] if tope else 0): x = None
                else: s.voto = v
        except _Tarde: x = None
        if x is None:
            S = max(vivos, key=lambda q: votos[q][0]); P = [S, tuple(i for i in range(k) if i not in S)]; f = list(quit[S]); H = list(G)
            for g in f: H.remove(g)
            x = (H, f); s.voto = votos[S]
        s.M = _monta(x[0], n, P); s.raras = x[1]; s.bloques = P; return s
class Ley:
    def __init__(s, c, G, V):
        s.c, s.V, s.n = c, V, len(G); s.ix = {v: i for i, v in enumerate(V)}; s.M = c.M; s.inv = {q: i for i, q in enumerate(zip(*[m[1] for m in c.M]))}
        d = [g[2] for g in G]; s.f = {}
        for x in d: s.f[x] = s.f.get(x, 0) + 1
        s.moda = max(s.f, key=s.f.get); cas = {}
        for o, u, x in G: t = cas.setdefault((o, u), {}); t[x] = t.get(x, 0) + 1
        s.tab = {k: max(t, key=t.get) for k, t in cas.items()}; mal = sum(sum(t.values()) - max(t.values()) for t in cas.values()); rep = sum(sum(t.values()) - 1 for t in cas.values())
        s.et = (mal + .5) / (rep + 2)                         # fallo de una casilla ya vista: veces que al repetirse salio otra cosa
        a, t = c.voto; s.ef = (t - a + len(c.raras) + 1.) / (t + len(c.raras) + 2)   # fallo de una casilla forzada: lo medido en la segunda mitad, mas las apartadas
        s.bits = sum(len(T) * math.log2(max(2, len(set(r)))) for _, r, T in c.M) + len(V) + 20 * len(c.raras)
    def inicia(s, o): return tuple(o)
    def avanza(s, z, u, o): return tuple(o)
    def _mira(s, z, u):
        "(etiqueta, fallo esperado, compatibles). etiqueta None si no hay prediccion unica"
        i = s.ix.get(tuple(z)); u = tuple(u)
        if i is None: return None, 1., None
        x = s.tab.get((i, u))
        if x is not None: return x, s.et, None
        t = [T.get((r[i], tuple(u[j] for j in B))) for B, r, T in s.M]
        if None not in t:
            x = s.inv.get(tuple(t))
            if x is not None: return x, s.ef, None
        if all(q is None for q in t): return None, 1., None
        C = [j for j in s.f if all(q is None or r[j] == q for q, (_, r, _) in zip(t, s.M))]; return None, 1., C or None     # solo algunos trozos saben: quedan las etiquetas que casan con ellos
    def _base(s, x): return (s.f.get(x, 0) + .5) / (s.n + .5 * (len(s.f) + 1))      # la frecuencia, con sitio para una etiqueta nueva (igual que el liston del nucleo)
    def predice(s, z, u):
        x, _, C = s._mira(z, u)
        if x is None: x = max(C, key=s.f.get) if C else s.moda
        return s.V[x]
    def logp(s, z, u, o):
        x, e, C = s._mira(z, u); y = s.ix.get(tuple(o), -1); b = s._base(y)
        if x is not None: p = (1 - e) * (y == x) + e * b
        elif C: w = sum(s.f[j] for j in C); p = .5 * (s.f[y] / w if y in C else 0.) + .5 * b
        else: p = b
        return max(-30., math.log(p))
    def texto(s): return f"{len(s.c.bloques)} mundos independientes; mandos de cada uno {s.c.bloques}; estados {[len(set(r)) for _, r, _ in s.M]}; excepciones {len(s.c.raras)}"
class Partido:
    nombre = 'cizalla'
    def __init__(s, rotas=.03): s.rotas = rotas
    def aplica(s, f): return all(t == 'entero' for t in f['salida']) and 2 <= len(f['entrada']) <= 7 and all(e for *_, e in f['entrada'])
    def ajusta(s, E, f, mem, seg):
        fin = time.process_time() + min(.7, .5 * seg); F = [(tuple(e[t][1]), tuple(e[t + 1][0]), tuple(e[t + 1][1])) for e in E for t in range(len(e) - 1)]
        if len(F) < 20: return []
        ix = {}; V = []
        for o, _, d in F:
            for x in (o, d):
                if x not in ix: ix[x] = len(V); V.append(x)
        if len(V) > 400 or len(V) < 2: return []
        G = [(ix[o], u, ix[d]) for o, u, d in F]; c = Cizalla(rotas=s.rotas).aprende(G, len(V), len(f['entrada']), fin)
        return [Ley(c, G, V)] if len(c.bloques) > 1 else []
LENGUAJES = [Partido()]
# ---------------------------------------------------------------- mundos propios de prueba (escritos antes de mirar resultados)
class _Mundo:
    """tipos: simbolo = 2 maquinas de 5 estados, 4 mandos de 3 valores, salida = un simbolo barajado
    tres = 3 maquinas de 3 estados, 6 mandos binarios, un simbolo barajado
    mezcla = 2 maquinas de 5 estados, DOS salidas que mezclan las dos: ((a+b)%5, (a+2b)%5)
    desigual = maquinas de 3 y 7 estados con 1 y 3 mandos de 3 valores, un simbolo barajado
    parejas = como simbolo pero con las dos coordenadas a la vista (no deberia aportar)
    junto = como simbolo pero la tabla entera al azar, sin partir (no deberia inventar nada)
    ruido = simbolo con un 5 % de salidas al azar, como en el banco comun (deberia perder el corte)
    raras = simbolo con un 1 % de casillas fijas cambiadas"""
    tol = 0
    def __init__(s, tipo, sem):
        import itertools as it
        r = s.r = np.random.default_rng([1919, sem]); s.t = tipo; n, por, v = dict(tres=((3, 3, 3), (2, 2, 2), 2), desigual=((3, 7), (1, 3), 3)).get(tipo, ((5, 5), (2, 2), 3)); s.n = n; p = sum(por); o = [int(i) for i in r.permutation(p)]; s.P = []; a = 0
        for q in por: s.P.append(tuple(sorted(o[a:a + q]))); a += q
        N = int(np.prod(n)); s.N = N; s.q = [int(x) for x in r.permutation(N)]; s.des = {x: i for i, x in enumerate(s.q)}; s.T = [{(e,) + c: int(r.integers(n[j])) for e in range(n[j]) for c in it.product(range(v), repeat=por[j])} for j in range(len(n))]; s.J = {}
        s.forma = dict(entrada=[(0, v - 1, True)] * p, salida=['entero'] * (2 if tipo in ('parejas', 'mezcla') else 1)); s.e = (0,) * len(n)
    def _ve(s, e):
        if s.t == 'parejas': return tuple(e)
        if s.t == 'mezcla': return ((e[0] + e[1]) % 5, (e[0] + 2 * e[1]) % 5)
        i = 0
        for x, m in zip(e, s.n): i = i * m + x
        return (s.q[i],)
    def _sig(s, u):
        e = s.e; k = (e, u)
        if s.t in ('junto', 'raras'):
            if k not in s.J: s.J[k] = tuple(int(s.r.integers(m)) for m in s.n) if s.t == 'junto' or s.r.random() < .01 else None
            if s.J[k] is not None: return s.J[k]
        return tuple(T[(x,) + tuple(u[i] for i in B)] for T, x, B in zip(s.T, e, s.P))
    def reset(s): s.e = (0,) * len(s.n); return s._ve(s.e)
    def limpio(s, u): return s._ve(s._sig(tuple(u)))
    def step(s, u):
        s.e = s._sig(tuple(u))
        if s.t == 'ruido' and s.r.random() < .05: s.e = tuple(int(s.r.integers(m)) for m in s.n)
        return s._ve(s.e)
if __name__ == '__main__':
    import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import nucleo
    tipo, n, sem, brazo = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); L = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x] + ([Partido()] if brazo else [])
    r = nucleo.examina(_Mundo(tipo, sem), nucleo.PhiCore(L, semilla=sem), n=n); r.update(tipo=tipo, n=n, k=sem, brazo=brazo); print(json.dumps(r, default=str))
