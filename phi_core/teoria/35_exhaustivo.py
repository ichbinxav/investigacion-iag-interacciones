# Comprobaciones exactas de los teoremas 1, 2 y 3 del documento 35 en casos pequenos.
import itertools, numpy as np
from fractions import Fraction as F
from math import log2
# T1: leyes = grupo Z2^k; orden de busqueda c; ganancia media de una ley falsa g elegida a ciegas
r = np.random.default_rng(0); mal = 0; n = 0
for k in (2, 3):
    m = 2**k
    ordenes = itertools.permutations(range(m)) if k == 2 else (tuple(r.permutation(m)) for _ in range(2000))
    for c in ordenes:
        c = [int(v) for v in c]
        P = [0]*m
        for v, f in zip(sorted((int(v) for v in r.integers(0, 9, m)), reverse=True), sorted(range(m), key=lambda f: c[f])): P[f] = v
        for g in range(1, m):
            n += 1
            mal += sum(c[f] - c[f ^ g] for f in range(m)) != 0
            mal += sum(P[f]*(c[f] - c[f ^ g]) for f in range(m)) > 0
print('T1 casos', n, 'fallos', mal)
# T2 y T3a: todas las tablas op de 2x2 y 3x3
for q in (2, 3):
    n = mal2 = mal3 = ciegas = latinas = 0
    for t in itertools.product(range(q), repeat=q*q):
        n += 1; filas = [t[i*q:i*q+q] for i in range(q)]
        H = [[f.count(y) for y in range(q)] for f in filas]
        for h in H:
            viable = [v for v in h if v]
            mal2 += F(len(viable), q)*F(sum(viable), len(viable)) != 1
        W = np.array(H)/q; p = W.mean(0)
        I = sum(W[a, y]*log2(W[a, y]/p[y]) for a in range(q) for y in range(q) if W[a, y])/q
        igual = all(h == H[0] for h in H); ciegas += igual
        latinas += all(max(h) == 1 for h in H)
        mal3 += igual != (I < 1e-12)
    print('q', q, 'tablas', n, 'fallos T2', mal2, 'fallos T3a', mal3, 'ciegas', ciegas, 'de ellas con filas biyectivas', latinas)
# capacidades (Blahut-Arimoto) y N necesario/suficiente
def cap(W):
    Q = np.full(len(W), 1/len(W))
    for _ in range(4000):
        p = Q@W
        with np.errstate(divide='ignore', invalid='ignore'): d = np.where(W > 0, W*np.log2(W/p), 0).sum(1)
        Q = Q*2**d; Q /= Q.sum()
    return float(np.log2((lambda s: s)(1)) + (Q*d).sum()), Q
def canal(op, pi):
    q = len(pi); W = np.zeros((q, q))
    for a in range(q):
        for b in range(q): W[a, op(a, b)] += pi[b]
    return W
for nom, op, pi in [('Y', lambda a, b: a & b, [.5, .5]), ('XOR', lambda a, b: a ^ b, [.5, .5]), ('XOR sesgo .9', lambda a, b: a ^ b, [.9, .1]),
                    ('max5', max, [.2]*5), ('suma5', lambda a, b: (a+b) % 5, [.2]*5), ('mult5', lambda a, b: a*b % 5, [.2]*5)]:
    W = canal(op, pi); C, Q = cap(W); u = np.full(len(W), 1/len(W)); Z = u@(np.sqrt(W)@np.sqrt(W).T)@u
    print(nom, 'capacidad %.4f' % C, 'Q', Q.round(2), 'Z %.4f' % Z, 'N para M=1000: cota inferior(e=.1) %s, suficiente(e=.1) %s' % ((round((.9*log2(1000)-1)/C, 1), round(log2(1000/.1)/-log2(Z), 1)) if C > 1e-9 else ('infinito', '-')))
