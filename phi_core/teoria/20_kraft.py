"""Ley de conservacion de la curiosidad (20.md, teorema 4): peso(casilla)=2^-coste suma 1; quien sabe estrictamente mas no puede costar <= en todas las leyes.
D exhaustivo con 4 leyes, muestreo con 5 y 6; E empates con saber distinto; F contraejemplo con preguntas de 3 respuestas."""
import itertools, random, time
from fractions import Fraction as Fr
from functools import lru_cache
def arboles(H, Q, meta, sigue, tope=4000):
    "Q: tuplas de respuestas por ley. Todas las preguntas usadas parten lo que queda"
    @lru_cache(None)
    def f(S):
        hecho = len({meta[h] for h in S}) == 1; o = set()
        if hecho: o.add((tuple((h, 0) for h in S), frozenset([S])))
        if not hecho or sigue:
            for q in Q:
                rs = sorted({q[h] for h in S})
                if len(rs) > 1:
                    for k in itertools.product(*[f(tuple(h for h in S if q[h] == r)) for r in rs]):
                        o.add((tuple(sorted((h, c + 1) for x in k for h, c in x[0])), frozenset().union(*[x[1] for x in k])))
                        if len(o) > tope: raise OverflowError
        return frozenset(o)
    return [(tuple(c for _, c in k), p) for k, p in f(tuple(H))]
def casa(p): return {h: c for c in p for h in c}
def refina(p, q):
    d = casa(q); return p != q and all(set(c) <= set(d[c[0]]) for c in p)
def nuevo(p, q):
    a, b = casa(p), casa(q); return any(a[x] != a[y] and b[x] == b[y] for x in a for y in a)
def mira(H, Q, meta, c):
    try: B = arboles(H, Q, meta, False); T = arboles(H, Q, meta, True)
    except OverflowError: c['saltados'] += 1; return
    c['kraft_mal'] += sum(sum(Fr(1, 2 ** t[k[0]]) for k in p) != 1 for t, p in T)
    cs = {b for b, _ in B}; ef = {b for b in cs if not any(x != b and all(i <= j for i, j in zip(x, b)) for x in cs)}
    for b, p in B:
        c['planes'] += 1
        for t, q in T:
            if all(i <= j for i, j in zip(t, b)):
                c['refina_gratis'] += refina(q, p)
                if b in ef: c['coste_distinto_en_eficiente'] += t != b; c['empate_con_saber_distinto'] += nuevo(q, p)
def cuenta(): return dict(planes=0, kraft_mal=0, refina_gratis=0, coste_distinto_en_eficiente=0, empate_con_saber_distinto=0, saltados=0)
if __name__ == '__main__':
    r = random.Random(1)
    for N, seg in ((4, 12), (5, 15), (6, 15)):
        H = range(N); P = [(0,) + x for x in itertools.product((0, 1), repeat=N - 1) if any(x)]; c = cuenta(); t = time.time(); n = 0
        if N == 4:
            M = [m for m in itertools.product(range(N), repeat=N) if m[0] == 0 and all(m[i] <= max(m[:i]) + 1 for i in range(1, N)) and max(m) > 0]
            for k in range(1, 8):
                for Q in itertools.combinations(P, k):
                    for m in M: mira(H, Q, m, c); n += 1
        else:
            while time.time() - t < seg: mira(H, r.sample(P, r.randint(2, 5)), tuple(r.randrange(r.choice((2, 3))) for _ in H), c); n += 1
        print('D', N, 'leyes,', 'exhaustivo' if N == 4 else 'muestra', n, 'problemas', c)
    # E: 8 leyes, meta = a xor b = c xor d
    H8 = [x for x in itertools.product((0, 1), repeat=4) if x[0] ^ x[1] == x[2] ^ x[3]]; Q = [tuple(x[i] for x in H8) for i in range(4)]; m = [x[0] ^ x[1] for x in H8]
    c = cuenta(); mira(range(8), Q, m, c); print('E dos rutas a la misma meta', c)
    # F: pregunta de 3 respuestas
    c = cuenta(); mira(range(3), [(0, 1, 1), (0, 1, 2)], (0, 1, 1), c); print('F con 3 respuestas (aqui la suma de 2^-coste no vale)', c)
