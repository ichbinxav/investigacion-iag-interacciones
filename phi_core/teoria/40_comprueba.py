"""Comprobaciones de 40.md. Uso: 40_comprueba.py canje|exhaustivo|maquina|pentagono|trampa|espejo"""
import sys, itertools, random
from fractions import Fraction as Q
import sympy as sp
x = sp.symbols('x')

def canje():
    # minimo de prod_j (R*S_j+1) sobre matrices enteras d x k inyectivas en {0..R}^k
    for d, k, R, c in [(1,2,1,4),(1,2,2,5),(1,2,3,6),(1,3,1,6),(1,3,2,11),(2,3,1,2),(2,3,2,3)]:
        caja = list(itertools.product(range(R+1), repeat=k)); mejor = None; n = 0
        filas = list(itertools.product(range(-c, c+1), repeat=k))
        if d == 2: filas = [f for f in filas if next((a for a in f if a), 1) > 0]  # signo de fila: sin perdida
        val = {f: [sum(a*b for a, b in zip(f, z)) for z in caja] for f in filas}
        for A in itertools.combinations_with_replacement(filas, d):
            n += 1; p = 1
            for f in A: p *= R*sum(map(abs, f))+1
            if mejor is not None and p >= mejor[0]: continue
            if len(set(zip(*[val[f] for f in A]))) == len(caja): mejor = (p, A)
        print(f'd={d} k={k} R={R} matrices={n} minimo={mejor[0]} teorema={(R+1)**k} con {mejor[1]}')

def exhaustivo():
    # q=1, k=1: V=Q[x]/p. Rival de dimension menor = Q[x]/g. Pasa si p=0 mod g y p/f!=0 mod g para todo factor f.
    for d, cp, cg in [(2,3,7),(3,2,5)]:
        mundos = rivales = malos = 0; sin = 0
        gs = [sp.Poly([1]+list(c), x) for e in range(1, d) for c in itertools.product(range(-cg, cg+1), repeat=e)]
        for c in itertools.product(range(-cp, cp+1), repeat=d):
            if c[-1] == 0: continue
            p = sp.Poly([1]+list(c), x); mundos += 1
            tests = [sp.quo(p, f) for f, _ in p.factor_list()[1]]
            igual = [g for g in gs if g.eval(0) != 0 and sp.rem(p, g).is_zero]
            rivales += len(igual)
            malos += sum(all(not sp.rem(t, g).is_zero for t in tests) for g in igual)
            sin += bool(igual)
        print(f'grado {d}: mundos={mundos}, rivales probados por mundo={len(gs)}, pasan la igualdad={rivales} (en {sin} mundos), pasan igualdad+desigualdades={malos}')

def mul(M, v): return tuple(sum(a*b for a, b in zip(f, v)) for f in M)
class Mundo:
    """Acciones 0..k-1 traslaciones, k.. giros; (accion, signo). Salida: etiqueta al azar por estado."""
    def __init__(s, Ms, vs, semilla):
        r = random.Random(semilla); d = len(vs[0]); P = sp.eye(d)
        for _ in range(4*d if d > 1 else 0):
            i, j = r.sample(range(d), 2); P[i, :] = P[i, :] + r.choice([-1, 1])*P[j, :]
        f = lambda A: [[int(a) for a in A.row(i)] for i in range(d)]
        Ms = [P*sp.Matrix(M)*P.inv() for M in Ms]
        s.M = [(f(M), f(M.inv())) for M in Ms]; s.v = [tuple(int(a) for a in P*sp.Matrix(v)) for v in vs]
        s.x0 = tuple(r.randint(-9, 9) for _ in range(d)); s.k = len(vs); s.r = r; s.et = {}; s.pasos = 0
    def anda(s, w):
        z = s.x0; s.pasos += len(w)
        for a, e in w:
            z = tuple(p+e*q for p, q in zip(z, s.v[a])) if a < s.k else mul(s.M[a-s.k][e < 0], z)
        if z not in s.et: s.et[z] = s.r.getrandbits(48)
        return s.et[z]

def inv(w): return [(a, -e) for a, e in reversed(w)]
def lazo(b, c):  # b=(i,g): suma c veces g v_i. Primero g^-1, luego t, luego g
    i, g = b; return inv(g)+[(i, 1 if c > 0 else -1)]*abs(c)+g
def camino(B, c): return [l for b, a in zip(B, c) if a for l in lazo(b, a)]

def descubre(m, k, q, C=2, tope=6):
    casa = m.anda([]); B = []; reg = {}; nig = 0
    def busca(b):
        for c in sorted(itertools.product(range(-C, C+1), repeat=len(B)), key=lambda c: sum(map(abs, c))):
            if m.anda(lazo(b, 1)+camino(B, [-a for a in c])) == casa: return c
    for i in range(k):
        c = busca((i, []))
        if c is None: B.append((i, []))
        else: nig += 1
        reg['v', i] = c if c is not None else len(B)-1
        n = 0
        while n < len(B):
            for j in range(q):
                if ('r', n, j) in reg: continue
                b = (B[n][0], B[n][1]+[(k+j, 1)]); c = busca(b)
                if c is None:
                    B.append(b); reg['r', n, j] = len(B)-1
                    if len(B) > tope: return None
                else: reg['r', n, j] = c; nig += 1
            n += 1
    d = len(B); vec = lambda c: [int(t == c) for t in range(d)] if isinstance(c, int) else list(c)+[0]*(d-len(c))
    Ms = [sp.Matrix(d, d, lambda a, b: vec(reg['r', b, j])[a]) for j in range(q)]
    vs = [vec(reg['v', i]) for i in range(k)]
    # desigualdades: un vector de cada submodulo minimo
    if q == 1 and k == 1:
        p = Ms[0].charpoly(x).as_expr(); p = sp.Poly(p, x); T = []
        for f, _ in p.factor_list()[1]:
            u = sp.zeros(d, 1); w = sp.Matrix(vs[0])
            for a in reversed(sp.quo(p, f).all_coeffs()): u += a*w; w = Ms[0]*w
            T.append(tuple(int(a) for a in u))
        cert = True
    elif q == 0: T = [tuple(vec(0))]; cert = d == 1
    else:  # irreducible si el algebra generada llena d x d (Burnside)
        L = [sp.eye(d)]; n = 0
        while n < len(L):
            for M in Ms:
                N = M*L[n]
                if sp.Matrix([list(a) for a in L+[N]]).rank() > len(L): L.append(N)
            n += 1
        cert = len(L) == d*d; T = [tuple(vec(0))]
    ok = all(m.anda(camino(B, t)) != casa for t in T)
    return d, nig, len(T), cert and ok, Ms, vs

def maquina():
    g4 = [[0,-1],[1,0]]; c5 = [[0,0,0,-1],[1,0,0,-1],[0,1,0,-1],[0,0,1,-1]]
    casos = {'solo 1 traslacion': ([], [(1,)]), 'solo 3 traslaciones': ([], [(1,0,0),(0,1,0),(0,0,1)]),
      'giro de 90, plano': ([g4], [(1,0)]), 'cizalla': ([[[1,1],[0,1]]], [(0,1)]), 'giro de 72': ([c5], [(1,0,0,0)]),
      'ciclo de 3 ejes (reducible)': ([[[0,0,1],[1,0,0],[0,1,0]]], [(1,0,0)]),
      'cubo, 2 giros': ([[[0,-1,0],[1,0,0],[0,0,1]], [[1,0,0],[0,0,-1],[0,1,0]]], [(1,0,0)])}
    for nom, (Ms, vs) in casos.items():
        q, k, d0 = len(Ms), len(vs), len(vs[0]); bien = 0; pas = []; ac = 0; tot = 0; cas = 0; vist = 0
        for sem in range(5):
            m = Mundo(Ms, vs, sem); r = descubre(m, k, q); pas.append(m.pasos)
            d, nig, nde, cert, F, w = r; bien += d == d0
            # juicio: paseos nuevos de 14 pasos; adivinar si vuelven a casa (misma parte de giro)
            casa = m.anda([]); rr = random.Random(100+sem); z = lambda u, a, e: None
            for _ in range(200):
                W = [(rr.randrange(k+q), rr.choice([-1, 1])) for _ in range(7)]
                W = W+inv(W)
                for i in rr.sample(range(14), 2):          # estropea dos pasos de traslacion
                    if W[i][0] < k: W[i] = (rr.randrange(k), rr.choice([-1, 1]))
                u = sp.zeros(d, 1)
                for a, e in W: u = u+e*sp.Matrix(w[a]) if a < k else (F[a-k] if e > 0 else F[a-k].inv())*u
                real = m.anda(W) == casa; ac += (u == sp.zeros(d, 1)) == real; tot += 1; cas += real
        print(f'{nom}: d={d0} acertada {bien}/5; igualdades={nig} (formula {(q-1)*d0+k}); desigualdades={nde}; certificada={cert}; pasos={min(pas)}-{max(pas)}; vuelve a casa: {ac}/{tot} aciertos, {cas} vuelven')

def pentagono():
    import math
    c5 = [[0,0,0,-1],[1,0,0,-1],[0,1,0,-1],[0,0,1,-1]]
    for h in (1, 2):
        w = [complex(math.cos(2*math.pi*h*i/5), math.sin(2*math.pi*h*i/5)) for i in range(4)]
        R = range(-3, 4); pts = [sum(a*b for a, b in zip(c, w)) for c in itertools.product(R, repeat=4)]
        print(f'plano {h}: {len(pts)} estados, {len(set((round(p.real,8),round(p.imag,8)) for p in pts))} puntos distintos; |v+Mv|/|v|={abs(w[0]+w[1]):.6f}')

def trampa():
    # la relacion verdadera x^2-3x+1 no cabe en C=2: cree dimension 3 y la desigualdad debe delatarlo
    for C in (2, 3):
        r = descubre(Mundo([[[3,-1],[1,0]]], [(1,0)], 0), 1, 1, C)
        print(f'C={C}: dimension creida={r[0]} (verdad 2), certificada={r[3]}')

def espejo():
    # rival de dimension 1 que imita cualquier experimento finito si la salida puede repetirse
    N, D = 10**4, 100
    for nom, letras in [('t y r con inversas', ['t','T','r','R']), ('t, r, s sin inversas', ['t','r','s'])]:
        L = 7; est = {}; choques = 0; n = 0
        for l in range(L+1):
            for w in itertools.product(letras, repeat=l):
                z = Q(3*D); a = 0; c = {}; pal = ''; n += 1
                for g in w:   # estado exacto en el mundo libre: (parte de giro, desplazamiento por prefijo)
                    if g in 'tT':
                        e = 1 if g == 't' else -1; z += e; key = a if 'R' in letras else pal; c[key] = c.get(key, 0)+e
                    elif g == 'R': z /= N; a -= 1
                    else: z = N*z + ((D if g == 'r' else 2*D) if 'R' not in letras else 0); a += 1; pal += g
                v = (a if 'R' in letras else pal, tuple(sorted((k, b) for k, b in c.items() if b)))
                choques += est.setdefault(z, v) != v
        print(f'{nom}: paseos={n}, estados del rival={len(est)}, confusiones={choques}')
globals()[sys.argv[1]]()
