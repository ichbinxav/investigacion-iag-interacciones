"""PHI-21 con semilla 42 y 40 palabras de 12 pasos: ¿da tambien 26.058 la bidireccional?"""
import random, sys, statistics as st
from collections import deque
from time import process_time as T
sys.path.insert(0, sys.argv[1])
from a4_bidireccional import OPS, INV, p, bi, uni, bola, con_bola, tabla
r = random.Random(42); obj = []
for _ in range(40):
    s = (1, 0)
    for _ in range(12): ga, gb = OPS[r.randrange(3)]; s = (ga*s[0] % p, (ga*s[1]+gb) % p)
    obj.append(s)
def uni_saca(t):
    d = {(1, 0): 0}; q = deque([(1, 0)]); e = 0
    while q:
        s = q.popleft()
        if s == t: return d[s], e
        a, b = s
        for ga, gb in OPS:
            e += 1; n = (ga*a % p, (ga*b+gb) % p)
            if n not in d: d[n] = d[s]+1; q.append(n)
def capas(t, regla, corte):
    if t == (1, 0): return 0, 0
    A = {(1, 0)}; B = {t}; fa = [(1, 0)]; fb = [t]; e = k = 0
    while True:
        lado = {'<=': len(fa) <= len(fb), '<': len(fa) < len(fb), 'altA': k % 2 == 0, 'altB': k % 2 == 1}[regla]; k += 1
        X, Y, f, G = (A, B, fa, OPS) if lado else (B, A, fb, INV); nx = []; hit = False
        for a, b in f:
            for ga, gb in G:
                e += 1; n = (ga*a % p, (ga*b+gb) % p)
                if n not in X:
                    X.add(n); nx.append(n)
                    if n in Y:
                        if corte == 'toca': return k, e
                        hit = True
        if hit: return k, e
        if lado: fa = nx
        else: fb = nx
u = [uni_saca(t) for t in obj]; print('uni', sum(x[1] for x in u), 'distancia media', st.mean(x[0] for x in u), 'max', max(x[0] for x in u))
for reg in ('<=', '<', 'altA', 'altB'):
    for c in ('toca', 'capa'):
        v = [capas(t, reg, c) for t in obj]; assert [x[0] for x in v] == [x[0] for x in u]; s = sum(x[1] for x in v)
        print(reg, c, s, '<<<<< 26.058' if s == 26058 else '')
R = {}; E = {}
def an(k, f): t0 = T(); x, e = f(); R.setdefault(k, []).append(T()-t0); E[k] = e; return x
def lote(f): v = [f(t) for t in obj]; return [x[0] for x in v], sum(x[1] for x in v)
def comp(): A, e = bola(6); x, f = lote(lambda t: con_bola(t, A, 6)); return x, e+f
def tab(): D, e = tabla(); return [int(D[a*p+b]) for a, b in obj], e
for rep in range(7):
    S = [an('unidireccional', lambda: lote(uni_saca)), an('bidireccional del documento', lambda: lote(lambda t: capas(t, '<=', 'capa'))), an('bidireccional, corta al tocar', lambda: lote(bi)), an('mitad compartida (bola r=6)', comp), an('tabla completa numpy + lecturas', tab)]
    assert all(s == S[0] for s in S)
for k in R: print(f'{k:34s} evaluaciones {E[k]:>8d}  ms mediana {1000*st.median(R[k]):8.2f} (min {1000*min(R[k]):.2f})  us/eval {1e6*st.median(R[k])/E[k]:.3f}')
