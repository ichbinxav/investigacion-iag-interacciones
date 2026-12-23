"""PHI-95..98: ¿con que objetivos da 330.504 una busqueda bidireccional en GL(4,2)?
Se prueban semillas 95..98 (numero del experimento, como salio en PHI-99) y variantes
corrientes de la busqueda; se mira la suma acumulada para cualquier numero de objetivos."""
import random, sys, itertools
sys.path.insert(0, sys.argv[1])
from b2_gl4 import mapa, OPS, ROOT, mover
from collections import deque
D, _ = mapa(); est = list(D); idx = {a: i for i, a in enumerate(est)}
VEC = [[idx[mover(a, i, j)] for i, j in OPS] for a in est]; dist = [D[a] for a in est]
def capas(t, regla, corte):
    """regla: menor(<=), menor(<), alterna(ident. primero), alterna(objetivo primero). corte: toca | capa"""
    if t == 0: return 0
    A = {0}; B = {t}; fa = [0]; fb = [t]; e = 0; k = 0
    while True:
        lado = {'<=': len(fa) <= len(fb), '<': len(fa) < len(fb), 'altA': k % 2 == 0, 'altB': k % 2 == 1}[regla]; k += 1
        X, Y, f = (A, B, fa) if lado else (B, A, fb); nx = []; hit = False
        for a in f:
            for b in VEC[a]:
                e += 1
                if b not in X:
                    X.add(b); nx.append(b)
                    if b in Y:
                        if corte == 'toca': return e
                        hit = True
        if hit: return e
        if lado: fa = nx
        else: fb = nx
def nodos(t, corte):
    """nodo a nodo alternando colas; corta al tocar (no siempre optimo) """
    if t == 0: return 0
    S = [{0}, {t}]; Q = [deque([0]), deque([t])]; e = 0; k = 0
    while True:
        a = Q[k].popleft()
        for b in VEC[a]:
            e += 1
            if b not in S[k]:
                S[k].add(b); Q[k].append(b)
                if b in S[1-k]: return e
        k = 1-k
VAR = {(r, c): (lambda t, r=r, c=c: capas(t, r, c)) for r in ('<=', '<', 'altA', 'altB') for c in ('toca', 'capa')}
VAR[('nodo', 'toca')] = lambda t: nodos(t, 0)
META = 330504
for v, f in VAR.items():
    memo = {}
    for s in range(90, 104):
        for modo in ('choice', 'sample', 'choices'):
            r = random.Random(s)
            m = [r.randrange(len(est)) for _ in range(0)]
            if modo == 'choice': m = [r.choice(range(len(est))) for _ in range(400)]
            elif modo == 'choices': m = r.choices(range(len(est)), k=400)
            else:
                for n in (50, 100, 150, 200, 250, 300):
                    r = random.Random(s); mm = r.sample(range(len(est)), n)
                    tot = sum(memo.setdefault(t, f(t)) if t not in memo else memo[t] for t in mm)
                    if tot == META: print('ACIERTO', v, s, modo, n)
                continue
            ac = 0
            for n, t in enumerate(m, 1):
                if t not in memo: memo[t] = f(t)
                ac += memo[t]
                if ac == META: print('ACIERTO', v, 'semilla', s, modo, 'n', n, flush=True)
                if n == 100 and modo == 'choice' and s in (95, 96, 97, 98): print(v, s, 'n=100 ->', ac)
                if ac > META: break
