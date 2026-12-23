"""45: acciones largas. Uso: python 45_insistir.py exacto | dp | azar | mundos | cerca | plan
Coste = parejas (estado, letra) imaginadas hasta ver la meta. Una pasada da el coste de TODAS las metas."""
import sys, itertools, random
from fractions import Fraction as F
from collections import deque
from functools import lru_cache
def corre(T, regla, s0=0):
    "T[u][s]. regla(info)->letra con parejas pendientes. Devuelve costes {estado: paso}, hondura, y traza [(m_faltan_de_n, cuentas)]"
    b = len(T); P = [deque([s0]) for _ in range(b)]; hon = {s0: 0}; cos = {}; c = [0]*b; nue = [0]*b; tr = [tuple(c)+(1,)]; t = 0
    while any(P):
        u, pila = regla(t, P, c, nue); s = P[u].pop() if pila else P[u].popleft(); t += 1; c[u] += 1; y = T[u][s]
        if y not in hon:
            hon[y] = hon[s]+1; cos[y] = t; nue[u] += 1
            for q in P: q.append(y)
        tr.append(tuple(c)+(len(hon),))
    return cos, hon, tr
def anchura(t, P, c, nue): return min((u for u in range(len(P)) if P[u]), key=lambda u: (c[u], u)), False
def insiste(t, P, c, nue): return next(u for u in range(len(P)) if P[u]), True
def horario(w, pila=True):
    def r(t, P, c, nue):
        for i in range(len(w)):
            if P[w[(t+i) % len(w)]]: return w[(t+i) % len(w)], pila
        return insiste(t, P, c, nue)
    return r
def reparto(eps):
    "a la letra 0 le toca 1-eps de los pasos, en orden de llegada"
    def r(t, P, c, nue):
        v = [u for u in range(len(P)) if P[u]]; f = [1-eps]+[eps/(len(P)-1)]*(len(P)-1)
        return min(v, key=lambda u: (c[u]+1)/f[u]), False
    return r
def fertil(eps):
    "la letra que mas estados nuevos da por paso; una de cada 1/eps veces, la menos usada. No sabe nada del mundo"
    k = round(1/eps)
    def r(t, P, c, nue):
        v = [u for u in range(len(P)) if P[u]]
        return (min(v, key=lambda u: c[u]) if t % k == k-1 else max(v, key=lambda u: ((nue[u]+1)/(c[u]+1), c[u]))), False
    return r
def rara(t, P, c, nue): v = [u for u in range(len(P)) if P[u]]; return v[(sum(nue)*7+t*t) % len(v)], bool((t+sum(nue)) % 2)
REG = {'anchura': anchura, 'insiste': insiste, 'abab': horario([0, 1]), 'aabb': horario([0, 0, 1, 1]), 'rara': rara}
def exacto():
    "martingala: E[ faltan / prod(1-c_u/n) ] = n-1 en todo paso (parando al agotar), sobre TODOS los mundos"
    for n, tipo in ((3, 'libre'), (3, 'perm'), (4, 'perm')):
        X = list(itertools.permutations(range(n)) if tipo == 'perm' else itertools.product(range(n), repeat=n))
        for nom, r in REG.items():
            S = {}; N = 0; tot = 0
            for T in itertools.product(X, repeat=2):
                N += 1; cos, h, tr = corre(T, r); tot += sum(n-x[-1] for x in tr[:-1])
                for t in range(2*n+1):
                    x = tr[min(t, len(tr)-1)]; m = n-x[-1]
                    if m:
                        if tipo == 'perm': p = F(1)*F(n-x[0], n)*F(n-x[1], n)
                        else: p = F(n-1, n)**(x[0]+x[1])
                        S[t] = S.get(t, 0)+F(m)/p
            print(tipo, n, nom, 'mundos', N, 'martingala exacta:', all(S[t] == N*(n-1) for t in S) and len(S) == 2*n+1, 'area media', F(tot, N*(n-1)), float(F(tot, N*(n-1))), flush=True)
def dp(tipo, n, b=2):
    "mejor y peor buscador posible (adaptativo cualquiera) y el que insiste. Estados vistos numerados por orden de llegada"
    @lru_cache(None)
    def V(k, T, modo):
        m = n-k; op = [(s, u) for u in range(b) for s in range(k) if T[u][s] is None]
        if not m or not op: return F(0)
        if modo == 'insiste': u = min(u for _, u in op); op = [max((s, x) for s, x in op if x == u)]
        if modo == 'codicioso':
            c = [sum(y is not None for y in t) for t in T]; q = max(c[u] for _, u in op); op = [o for o in op if c[o[1]] == q]
        R = []
        for s, u in op:
            usados = {y for y in T[u] if y is not None} if tipo == 'perm' else set(); den = n-len(usados); v = F(m, n-1)
            for y in range(k+1):
                if y in usados: continue
                T2 = [list(t) for t in T]; T2[u][s] = y; k2 = k
                if y == k: k2 = k+1; [t.append(None) for t in T2]
                v += F(m if y == k else 1, den)*V(k2, tuple(map(tuple, T2)), modo)
            R.append(v)
        return max(R) if modo in ('peor', 'codicioso') else min(R)
    return {x: V(1, ((None,),)*b, x) for x in ('mejor', 'peor', 'insiste', 'codicioso')}
def media(T, r):
    cos, h, _ = corre(T, r); return sum(cos.values())/len(cos), sum(h.values())/len(cos)
def tabla(nombre, hace, rep, reglas):
    R = {k: [0, 0] for k in reglas}; rr = random.Random(5)
    for _ in range(rep):
        T, n = hace(rr)
        for k, r in reglas.items():
            a, h = media(T, r); R[k][0] += a/n/rep; R[k][1] += h/rep
    print(f'{nombre:34s}', '  '.join(f'{k} {a:.3f} (plan {h:.1f})' for k, (a, h) in R.items()), flush=True)
RR = {'anchura': anchura, 'insiste': insiste, 'reparto.1': reparto(.1), 'fertil.1': fertil(.1)}
def perm(n, b): return lambda r: ([r.sample(range(n), n) for _ in range(b)], n)
def libre(n, b):
    def f(r):
        T = [[r.randrange(n) for _ in range(n)] for _ in range(b)]; return T, len(corre(T, anchura)[1])
    return f
def invol(n, b):
    def f(r):
        T = []
        for _ in range(b):
            p = r.sample(range(n), n); t = [0]*n
            for i in range(0, n, 2): t[p[i]] = p[i+1]; t[p[i+1]] = p[i]
            T.append(t)
        return T, n
    return f
def desde(s0, G):
    "mundo con sentido: G lista de funciones; el orden de las letras se baraja"
    def f(r):
        g = G[:]; r.shuffle(g); I = {s0: 0}; L = [s0]
        for s in L:
            for h in g:
                y = h(s)
                if y not in I: I[y] = len(L); L.append(y)
        return [[I[h(s)] for s in L] for h in g], len(L)
    return f
def azar():
    for b in (2, 4, 8):
        n = 400; print('b', b, 'prediccion anchura', round(b/(b+1), 3), 'insiste 0.5')
        tabla(f'permutaciones n={n} b={b}', perm(n, b), 60, RR)
        tabla(f'libre n={n} b={b}', libre(n, b), 60, RR)
        tabla(f'involuciones n={n} b={b}', invol(n, b), 60, RR)
    tabla('orden de letras, b=2', perm(400, 2), 60, {k: REG[k] for k in ('anchura', 'abab', 'aabb')})
def lista():
    sw = lambda s: (s[1], s[0])+s[2:]; ro = lambda s: s[1:]+s[:1]; ro2 = lambda s: s[-1:]+s[:-1]
    def dep(i, d):
        def f(s): x = list(s); x[i] = max(0, min(6, x[i]+d)); return tuple(x)
        return f
    def boton(i): return lambda s: tuple(v ^ (abs(j-i) < 2) for j, v in enumerate(s))
    def hanoi(a, c):
        def f(s):
            A = [i for i, x in enumerate(s) if x == a]; C = [i for i, x in enumerate(s) if x == c]
            if not A or (C and C[0] < A[0]): return s
            return s[:A[0]]+(c,)+s[A[0]+1:]
        return f
    L = 20
    M = {'barajar 6 (cambio, giro)': desde(tuple(range(6)), [sw, ro]), 'barajar 6 (cambio, giro, desgiro)': desde(tuple(range(6)), [sw, ro, ro2]),
         'toro 20x20, 4 letras': desde((0, 0), [lambda s: ((s[0]+1) % L, s[1]), lambda s: ((s[0]-1) % L, s[1]), lambda s: (s[0], (s[1]+1) % L), lambda s: (s[0], (s[1]-1) % L)]),
         'contadores 7x7x7 con tope': desde((0, 0, 0), [dep(i, d) for i in range(3) for d in (1, -1)]),
         'luces 9 (involuciones)': desde((0,)*9, [boton(i) for i in range(9)]), 'hanoi 5': desde((0,)*5, [hanoi(a, c) for a in range(3) for c in range(3) if a != c]),
         'pasillo 200, 1 letra buena de 4': desde(0, [lambda s: min(s+1, 199), lambda s: s, lambda s: s, lambda s: 0])}
    return M
def mundos():
    for x, h in lista().items(): tabla(x, h, 24, RR)
def cerca():
    "metas cerca: coste medio de las metas a distancia 1..3 y peor cociente fertil/anchura; y el seguro (la mitad de pasos en anchura)"
    seg = lambda t, P, c, nue: fertil(.1)(t, P, c, nue) if t % 2 else anchura(t, P, c, nue)
    for x, h in lista().items():
        rr = random.Random(9); S = [0, 0]; Q = 0; N = 0
        for _ in range(24):
            T, n = h(rr); A, d, _x = corre(T, anchura); B, _y, _x = corre(T, fertil(.1))
            for g in A:
                Q = max(Q, B[g]/A[g])
                if d[g] <= 3: S[0] += A[g]; S[1] += B[g]; N += 1
        print(f'{x:34s} metas a 3 o menos: anchura {S[0]/N:.1f} fertil {S[1]/N:.1f}; peor cociente en una meta {Q:.1f}', flush=True)
def plan():
    "el planificador de verdad (planifica.py, sin tocarlo) con la ley exacta, contra la regla fertil. Coste = pasos imaginados"
    import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import planifica as p
    class Ley:
        bits = 1
        def __init__(s, T): s.T = T
        def inicia(s, o): return int(o[0])
        def predice(s, z, u): return (s.T[u[0]][z],)
        def avanza(s, z, u, o): return s.T[u[0]][z]
        def logp(s, z, u, o): return 0. if o == s.predice(z, u) else -30.
    cuenta = [0]; viejo = p.Sim.paso
    def paso(s, z, u): cuenta[0] += 1; return viejo(s, z, u)
    p.Sim.paso = paso; rr = random.Random(3)
    for x, h in lista().items():
        A = B = la = lb = ok = 0; N = 12
        for _ in range(N):
            T, n = h(rr); g = rr.randrange(1, n); cuenta[0] = 0; f = {'entrada': [(0, len(T)-1, True)], 'salida': ['entero']}
            pl = p.planifica(Ley(T), 0, f, lambda o: float(o[0] != g), 300, 1.5); s = 0; A += cuenta[0]
            for u in pl:
                s = T[u[0]][s]
                if s == g: break
            ok += s == g; la += len(pl); c, d, _x = corre(T, fertil(.1)); B += c[g]; lb += d[g]
        print(f'{x:34s} planifica: llega {ok}/{N} pasos {A/N:.0f} plan {la/N:.1f} | fertil: pasos {B/N:.0f} plan {lb/N:.1f}', flush=True)
if __name__ == '__main__':
    q = sys.argv[1]
    if q == 'dp':
        for t, n, b in (('libre', 3, 2), ('perm', 3, 2), ('perm', 4, 2), ('perm', 3, 3), ('libre', 4, 2), ('perm', 5, 2)): print(t, n, b, {k: (str(v), round(float(v), 4)) for k, v in dp(t, n, b).items()}, flush=True)
    else: globals()[q]()
