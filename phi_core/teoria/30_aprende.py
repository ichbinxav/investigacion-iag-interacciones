"""Aprendiz de tiempos propios frente al mismo aprendiz sin partir. Mundo = caja negra: palabra -> salida (coste = longitud + 1)."""
import random, statistics as st, sys
from math import gcd, lcm
import numpy as np
class Mundo:
    def __init__(s, r, tams, modo, q=101):
        s.n = 0; s.modo = modo; s.q = q; s.k = 2 * len(tams); s.t = tams; s.D = []; s.f = []
        for t in tams:
            p = list(range(t)); r.shuffle(p); a = [0]*t
            for i in range(t): a[p[i]] = p[(i+1) % t]          # un ciclo: todo alcanzable
            s.D.append([a, [r.randrange(t) for _ in range(t)]]) # segunda accion arbitraria, puede no tener vuelta
            s.f.append([r.randrange(q) for _ in range(t)])
        s.h = [r.randrange(q) for _ in range(3)]
        s.g = {}; s.r = r
    def __call__(s, w):
        s.n += len(w) + 1; e = [0]*len(s.t)
        for a in w: e[a//2] = s.D[a//2][a % 2][e[a//2]]
        x = sum(f[i] for f, i in zip(s.f, e))
        if s.modo == 'dia': x += s.h[len(w) % 3]                # todas las acciones mueven ademas un reloj de 3
        if s.modo == 'puerta': x = s.f[0][e[0]] * s.f[1][e[1]] + s.f[2][e[2]]
        return x
class Tope(Exception): pass
def tabla(M, A, r, tope, azar=60):
    """tabla de observacion clasica (L*) con las letras A; devuelve predictor"""
    memo = {}
    def o(w):
        if w not in memo:
            if M.n > tope: raise Tope
            memo[w] = M(w)
        return memo[w]
    E = [()]; 
    while True:
        S = [()]; F = {tuple(o(e) for e in E): 0}; T = []; i = 0
        while i < len(S):
            fila = {}
            for a in A:
                w = S[i] + (a,); x = tuple(o(w + e) for e in E)
                if x not in F: F[x] = len(S); S.append(w)
                fila[a] = F[x]
            T.append(fila); i += 1
        def pred(w, T=T, S=S):
            z = 0
            for a in w: z = T[z][a]
            return memo[S[z]]
        for _ in range(azar):
            w = tuple(r.choice(A) for _ in range(r.randint(1, 25)))
            if pred(w) != o(w):
                for j in range(1, len(w) + 1):                 # todos los sufijos del contraejemplo
                    if w[j:] not in E: E.append(w[j:])
                break
        else: return pred, len(S), T, S
def periodo(T):
    n, p, g = {0: 0}, [0], 0
    for x in p:
        for y in T[x].values():
            if y not in n: n[y] = n[x] + 1; p.append(y)
            else: g = gcd(g, n[x] + 1 - n[y])
    return g or 1
def relojes(M, r, tope, dia=True, prueba=25):
    k = M.k; pad = list(range(k)); al = lambda m: tuple(r.randrange(k) for _ in range(r.randint(0, m)))
    def raiz(x):
        while pad[x] != x: x = pad[x]
        return x
    for vuelta in range(3):                                    # si la suma falla, busca mas choques antes de rendirse
        for a in range(k):
            for b in range(a):
                if raiz(a) == raiz(b): continue
                for _ in range(prueba * 2**vuelta):
                    u, v = al(8), al(4)
                    if M(u + (a, b) + v) != M(u + (b, a) + v): pad[raiz(a)] = raiz(b); break
        B = {}
        for a in range(k): B.setdefault(raiz(a), []).append(a)
        B = list(B.values())
        if len(B) == 1: break
        H = [tabla(M, b, r, tope) for b in B]; m = 1
        for h in H: m = lcm(m, periodo(h[2]))
        if not dia or m > 200: m = 1
        ini = [sum(h[1] for h in H[:i]) for i in range(len(H) + 1)]; bl = {a: i for i, b in enumerate(B) for a in b}
        def marcas(w):
            z = [0]*len(B)
            for a in w: i = bl[a]; z[i] = H[i][2][z[i]][a]
            v = np.zeros(ini[-1] + m); v[ini[-1] + len(w) % m] = 1
            for i, x in enumerate(z): v[ini[i] + x] = 1
            return v
        W = [al(40) for _ in range(3 * (ini[-1] + m))] + [w for h in H for w in h[3]]  # cada estado, al menos una vez
        c = np.linalg.lstsq(np.array([marcas(w) for w in W]), np.array([M(w) for w in W], float), rcond=None)[0]
        p = lambda w: int(round(float(marcas(w) @ c)))
        if all(p(w) == M(w) for w in (al(40) for _ in range(60))): return p, B, ini[-1]
    p, n, *_ = tabla(M, list(range(k)), r, tope); return p, [list(range(k))], n
def uno(sem, tams, modo, cual, tope):
    r = random.Random(sem); M = Mundo(r, tams, modo); r = random.Random(sem + 10**6)
    try:
        if cual != 'entero': p, B, n = relojes(M, r, tope, cual == 'relojes')
        else: p, n, *_ = tabla(M, list(range(M.k)), r, tope); B = [0]
    except Tope: return None
    c = M.n; W = [tuple(r.randrange(M.k) for _ in range(60)) for _ in range(300)]
    return c, sum(p(w) == M(w) for w in W) / 300, len(B), n
if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    for modo, tams in (('suma', (3, 4, 5)), ('suma', (5, 6, 7)), ('dia', (3, 4, 5)), ('dia', (5, 6, 7)), ('puerta', (3, 4, 5))):
        for cual in ('relojes', 'sin_dia', 'entero'):
            R = [uno(i, tams, modo, cual, 400000) for i in range(N)]; ok = [x for x in R if x]
            if not ok: print(modo, tams, cual, 'ninguno acaba con el tope'); continue
            print(modo, tams, cual, 'acaban %d/%d' % (len(ok), N), 'pasos mediana', st.median(x[0] for x in ok), 'min-max', min(x[0] for x in ok), max(x[0] for x in ok), 'acierto medio %.4f peor %.4f' % (st.mean(x[1] for x in ok), min(x[1] for x in ok)), 'bloques', sorted(x[2] for x in ok), 'estados guardados', st.median(x[3] for x in ok), flush=True)
