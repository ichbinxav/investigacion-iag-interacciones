"""Mundos de PRACTICA escritos por quien construye el agente. No son el examen. Grupo A: para construir. Grupo B: solo para mirar si generaliza.
vida_A(v), vida_B(v): 5 mundos del catalogo y 5 ajenos, como el examen. Semillas con raiz 7300/7400."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'comun'))
import numpy as np
from mundo import *
OPS = [lambda x, y: x + y, lambda x, y: x - y, max, min, lambda x, y: x * y]
class Ajeno(Mundo):
    def __init__(self, efectos, eps, raras, h0=None, g=None): self.efectos, self.eps, self.raras, self.h0, self.g = efectos, eps, raras, h0, g
    def oculto0(self, r): return None if self.h0 is None else self.h0(r)
    def tocadas(self, a): return tuple(self.efectos[a])
    def dinamica(self, s, a, h):
        s2 = list(s)
        for i, l in self.efectos[a].items(): s2[i] = valor(l, s) if isinstance(l, tuple) else int(l(s, h, i)) % K
        return tuple(s2), h if self.g is None else self.g(s, a, h)
def ley(r, B): return B[int(r.integers(len(B)))] if r.random() < .5 else LEYES[int(r.integers(len(LEYES)))]
V = lambda r, n: [int(x) for x in r.choice(M, n, replace=False)]
def dos(r, B): return (lambda l1, l2: (lambda k, s: valor(l1 if k else l2, s)))(ley(r, B), ley(r, B))
# cada familia: (r, B) -> (hacedor de ley para un objetivo, h0, g)
def lineal(r, B):
    v = V(r, int(r.integers(3, 5))); c = r.integers(1, K, len(v)); d = int(r.integers(K)); return (lambda s, h, i: sum(int(q) * s[j] for q, j in zip(c, v)) + d), None, None
def anidada(r, B):
    x, y, z = V(r, 3); p, q = OPS[int(r.integers(5))], OPS[int(r.integers(5))]; d = int(r.integers(K)); return (lambda s, h, i: q(p(s[x], s[y]) % K, s[z]) + d), None, None
def umbral(r, B): f = dos(r, B); x = int(r.integers(M)); t = int(r.integers(1, K)); return (lambda s, h, i: f(s[x] >= t, s)), None, None
def tabla1(r, B): x = int(r.integers(M)); T = r.integers(0, K, K); return (lambda s, h, i: T[s[x]]), None, None
def retardo(r, B): l = ley(r, B); return (lambda s, h, i: valor(l, h) if h else s[i]), (lambda r: ()), (lambda s, a, h: tuple(s))
def fase(r, B): P = int(r.integers(2, 4)); L = [ley(r, B) for _ in range(P)]; return (lambda s, h, i: valor(L[h], s)), (lambda r: 0), (lambda s, a, h: (h + 1) % P)
def modo(r, B): f = dos(r, B); return (lambda s, h, i: f(h, s)), (lambda r: int(r.integers(2))), None
def interruptor(r, B): f = dos(r, B); b = int(r.integers(A)); return (lambda s, h, i: f(h, s)), (lambda r: 0), (lambda s, a, h: h ^ (a == b))
def cuenta(r, B): v = int(r.integers(K)); d = int(r.integers(K)); j = int(r.integers(M)); m = int(r.integers(2)); return (lambda s, h, i: sum(q == v for q in s) + d + m * s[j]), None, None
def iguales(r, B): f = dos(r, B); x, y = V(r, 2); return (lambda s, h, i: f(s[x] == s[y], s)), None, None
def mediana(r, B): v = V(r, 3); d = int(r.integers(K)); return (lambda s, h, i: sorted(s[j] for j in v)[1] + d), None, None
def previa(r, B): f = dos(r, B); b = set(V(r, 3)); return (lambda s, h, i: f(h in b, s)), (lambda r: -1), (lambda s, a, h: a)
def cuadrado(r, B): x, y = V(r, 2); c = int(r.integers(1, K)); d = int(r.integers(K)); return (lambda s, h, i: s[x] ** 2 + c * s[y] + d), None, None
def tabla2(r, B): x, y = V(r, 2); T = r.integers(0, K, (K, K)); return (lambda s, h, i: T[s[x], s[y]]), None, None
def resorte(r, B): f = dos(r, B); x = int(r.integers(M)); v = int(r.integers(K)); return (lambda s, h, i: f(h, s)), (lambda r: int(r.integers(2))), (lambda s, a, h: h ^ (s[x] == v))
def reloj(r, B): f = dos(r, B); t = int(r.integers(3, 6)); return (lambda s, h, i: f(h >= t, s)), (lambda r: 0), (lambda s, a, h: min(h + 1, t))
def retardo2(r, B): x, y = V(r, 2); d = int(r.integers(K)); return (lambda s, h, i: h[0] + s[y] + d), (lambda r: (0, 0)), (lambda s, a, h: (h[1], s[x]))
def tresramas(r, B): L = [ley(r, B) for _ in range(3)]; x = int(r.integers(M)); return (lambda s, h, i: valor(L[0 if s[x] < 2 else 1 if s[x] < 4 else 2], s)), None, None
def posicion(r, B): d = int(r.integers(K)); j = int(r.integers(M)); return (lambda s, h, i: int(np.argmax(s)) + d + s[j]), None, None
# grupo C: a proposito FUERA de lo que el agente sabe escribir. Mide la reserva y que no se invente cosas
def doble(r, B): x, y, z, w = V(r, 4); p, q, o = [OPS[int(k)] for k in r.integers(0, 5, 3)]; d = int(r.integers(K)); return (lambda s, h, i: o(p(s[x], s[y]) % K, q(s[z], s[w]) % K) + d), None, None
def arbol(r, B): L = [ley(r, B) for _ in range(4)]; x, y = V(r, 2); a, b = r.integers(1, K, 2); return (lambda s, h, i: valor(L[(s[x] >= a) + 2 * (s[y] >= b)], s)), None, None
def posley(r, B): l = ley(r, B); return (lambda s, h, i: int(np.argmax(s)) + valor(l, s)), None, None
def tresmodos(r, B): L = [ley(r, B) for _ in range(3)]; b = int(r.integers(A)); return (lambda s, h, i: valor(L[h], s)), (lambda r: int(r.integers(3))), (lambda s, a, h: (h + (a == b)) % 3)
def puertanidada(r, B): f = dos(r, B); x, y, z = V(r, 3); c = int(r.integers(2, 6)); return (lambda s, h, i: f((s[x] * s[y] + s[z]) % K >= c - 1, s)), None, None
def memoley(r, B): l = ley(r, B); x = int(r.integers(M)); return (lambda s, h, i: valor(l, s) + 2 * h), (lambda r: 0), (lambda s, a, h: max(h, s[x]))
def acumcond(r, B): x, y = V(r, 2); v = int(r.integers(K)); return (lambda s, h, i: s[y] + h), (lambda r: 0), (lambda s, a, h: (h + (s[x] >= v) + (a % 2)) % K)
def tabla3(r, B): v = V(r, 3); T = r.integers(0, K, (3, 3, 3)); return (lambda s, h, i: T[tuple((s[j] + 1) // 2 for j in v)]), None, None
# grupo D: acciones que tocan muchas variables a la vez o guardan cosas. Solo para comprobar que no se rompe ni se pasa de tiempo
def _multi(f): f.multi = True; return f
@_multi
def ordena(r, B): v = sorted(V(r, int(r.integers(3, 6)))); return {i: (lambda s, h, _, q=q: sorted(s[j] for j in v)[q]) for q, i in enumerate(v)}, None, None
@_multi
def automata(r, B): n = int(r.integers(3, 6)); v = V(r, n); c = r.integers(1, K, 3); return {i: (lambda s, h, _, q=q: int(c[0]) * s[v[q - 1]] + int(c[1]) * s[v[q]] + int(c[2]) * s[v[(q + 1) % n]]) for q, i in enumerate(v)}, None, None
@_multi
def cambiosi(r, B): x, y, z = V(r, 3); t = int(r.integers(1, K)); return {x: lambda s, h, _: s[y] if s[z] >= t else s[x], y: lambda s, h, _: s[x] if s[z] >= t else s[y]}, None, None
@_multi
def gira(r, B): n = int(r.integers(3, 6)); v = V(r, n); return {i: (lambda s, h, _, q=q: s[v[(q + 1 + h) % n]]) for q, i in enumerate(v)}, (lambda r: int(r.integers(2))), (lambda s, a, h: 1 - h)
@_multi
def ranura(r, B): x, y = V(r, 2); d = int(r.integers(1, K)); return {x: lambda s, h, _: h, y: lambda s, h, _: s[y] + h + d}, (lambda r: int(r.integers(K))), (lambda s, a, h: s[x] if a < 3 else h)
@_multi
def tablas3(r, B): n = 4; v = V(r, n); T = r.integers(0, K, (n, K, K)); return {i: (lambda s, h, _, q=q: T[q][s[v[q]], s[v[q - 1]]]) for q, i in enumerate(v)}, None, None
FD = [ordena, automata, cambiosi, gira, ranura, tablas3]
FC = [doble, arbol, posley, tresmodos, puertanidada, memoley, acumcond, tabla3]
FA = [lineal, anidada, umbral, tabla1, retardo, fase, modo, interruptor]
FB = [cuenta, iguales, mediana, previa, cuadrado, tabla2, resorte, reloj, retardo2, tresramas, posicion]
def VAL(l, X):
    o, i, j, c = l
    if o == 'lin': v = i * X[:, j]
    elif o == 'cte': v = np.zeros(len(X), int)
    else: x, y = X[:, i], X[:, j]; v = x + y if o == 'suma' else x - y if o == 'resta' else np.maximum(x, y) if o == 'max' else np.minimum(x, y) if o == 'min' else x * y
    return (v + c) % K
def vale(m, r, acc, n=400):
    "la mejor ley del catalogo falla al menos el 25 % sin ruido, en paseos al azar"
    S0 = {a: [] for a in acc}
    while min(len(v) for v in S0.values()) < n // 4:
        s, h = m.inicio(r)
        for _ in range(20):
            a = int(r.integers(A)); q, h2 = m.dinamica(s, a, h)
            if a in S0: S0[a].append((s, q))
            s, h = q, h2
    for a in acc:
        peor = 0
        si = np.array([s for s, q in S0[a]]); q2 = np.array([q for s, q in S0[a]])
        for i in m.tocadas(a): peor = max(peor, 1 - max((VAL(l, si) == q2[:, i]).mean() for l in LEYES))
        if peor < .25: return False
    return True
def _vida(v, F, raiz, mundos=10):
    r = np.random.default_rng([raiz, v]); B = bolsa(r); o = r.permutation([0] * (mundos // 2) + [1] * (mundos - mundos // 2)); out = []; n = int(r.integers(len(F)))
    for aj in o:
        eps = float(r.choice(RUIDOS))
        if not aj: out.append(dict(mundo=MundoCatalogo(efectos_catalogo(r, B), eps), tipo='catalogo', ajena=False, acciones_ajenas=[])); continue
        fam = F[n % len(F)]; n += 1
        while True:
            E = efectos_catalogo(r, B); acc = sorted(int(x) for x in r.choice(A, int(r.integers(1, 4)), replace=False)); f, h0, g = fam(r, B)
            for a in acc:
                if isinstance(f, dict): E[a] = dict(f)
                else: E[a][sorted(E[a])[0]] = f                                       # las acciones ajenas comparten la ley
            m = Ajeno(E, eps, acc, h0, g)
            if vale(m, r, acc): break
        out.append(dict(mundo=m, tipo=fam.__name__, ajena=True, acciones_ajenas=acc))
    return out
def vida_A(v): return _vida(v, FA, 7300)
def vida_B(v): return _vida(v, FB, 7400)
def vida_C(v): return _vida(v, FC, 7500)
def vida_D(v): return _vida(v, FD, 7600)
