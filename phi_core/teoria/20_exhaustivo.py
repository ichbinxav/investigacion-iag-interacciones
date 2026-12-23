"""Comprobacion exhaustiva de los teoremas de 20.md con 4 leyes posibles y preguntas de si/no.
Un arbol de preguntas = (coste por ley, casillas finales). La casilla final de h es lo que se sabe al acabar si la ley es h."""
import itertools, random
from fractions import Fraction as Fr
from functools import lru_cache
N = 4; H = tuple(range(N))
PREG = [frozenset(c) for k in (1, 2) for c in itertools.combinations(H, k) if k == 1 or 0 in c]      # 7 biparticiones
def particiones(xs):
    if not xs: yield []; return
    a, r = xs[0], xs[1:]
    for p in particiones(r):
        yield [[a]] + p
        for i in range(len(p)): yield p[:i] + [[a] + p[i]] + p[i + 1:]
METAS = [tuple(next(i for i, c in enumerate(p) if h in c) for h in H) for p in particiones(list(H)) if len(p) > 1]
def arboles(Q, meta, sigue):
    "todos los arboles que alcanzan la meta; si sigue=False paran en cuanto la meta es segura"
    @lru_cache(None)
    def f(S):
        hecho = len({meta[h] for h in S}) == 1; o = set()
        if hecho: o.add((tuple((h, 0) for h in sorted(S)), frozenset([S])))
        if not hecho or sigue:
            for q in Q:
                a, b = S & q, S - q
                if a and b:
                    for (ca, pa), (cb, pb) in itertools.product(f(a), f(b)): o.add((tuple(sorted((h, c + 1) for h, c in ca + cb)), pa | pb))
        return frozenset(o)
    return [(tuple(c for _, c in k), p) for k, p in f(frozenset(H))]
def casilla(p, h): return next(c for c in p if h in c)
def pares(p): return {(a, b) for a, b in itertools.combinations(H, 2) if casilla(p, a) != casilla(p, b)}
def menor(a, b): return all(x <= y for x, y in zip(a, b))
# ---- A. libro de cuentas <=> garantia en todos los mundos compatibles (2 universos seguidos)
casos = fallos = rotos = 0
for nq in (2, 3, 7):
    for Q in itertools.combinations(PREG, nq):
        for meta in METAS:
            B = arboles(Q, meta, False)
            if not B: continue
            T = arboles(Q, meta, True)
            for b, _ in B[:6]:
                hojas = {(t[min(c)], min(b[h] for h in c), max(b[h] for h in c)) for t, p in T for c in p}
                vals = {(t[min(c)], tuple(sorted({b[h] for h in c}))) for t, p in T for c in p}
                for (t1, v1), (t2, v2) in itertools.product(vals, repeat=2):
                    for eps, F0 in ((Fr(0), 0), (Fr(1, 4), 0), (Fr(1, 2), 1)):
                        libro = F0 + (1 + eps) * min(v1) - t1 >= 0 and F0 + (1 + eps) * (min(v1) + min(v2)) - t1 - t2 >= 0
                        real = all(t1 <= F0 + (1 + eps) * x for x in v1) and all(t1 + t2 <= F0 + (1 + eps) * (x + y) for x in v1 for y in v2)
                        casos += 1; fallos += libro != real; rotos += not real
print(f'A. libro <=> garantia: {casos} casos, {fallos} desacuerdos, {rotos} incumplen la garantia')
# ---- B. curiosidad gratis cambiando de ruta
tot = gr = totp = grp = opaco = 0
for nq in range(1, 8):
    for Q in itertools.combinations(PREG, nq):
        for meta in METAS:
            B = arboles(Q, meta, False)
            if not B: continue
            T = arboles(Q, meta, True); ef = {b for b, _ in B if not any(c != b and menor(c, b) for c, _ in B)}
            TP = [(t, p, pares(p)) for t, p in T]
            for b, p in B:
                x = any(menor(t, b) and q - pares(p) for t, _, q in TP); tot += 1; gr += x
                if b in ef: totp += 1; grp += x
print(f'B. planes base: {tot}; con curiosidad gratis por otra ruta {gr} ({gr/tot:.1%}). Solo planes base no mejorables: {totp}; {grp} ({grp/totp:.1%})')
# ---- C. con el hilo base fijo: sobrecoste 0 => se sabe exactamente lo mismo que sin curiosidad
r = random.Random(0); n0 = mal = peor = 0
def base_azar(Q, meta, S):
    if len({meta[h] for h in S}) == 1: return None
    U = [q for q in Q if S & q and S - q]
    if not U: raise ValueError
    q = r.choice(U); return (q, base_azar(Q, meta, S & q), base_azar(Q, meta, S - q))
hechos = 0
while hechos < 20000:
    Q = r.sample(PREG, r.randint(2, 7)); meta = r.choice(METAS)
    try: B = base_azar(Q, meta, frozenset(H))
    except ValueError: continue
    hechos += 1; cur = r.sample(Q, r.randint(1, len(Q)))
    for h in H:
        camino = []; n = B
        while n: camino.append(n[0]); n = n[1] if h in n[0] else n[2]
        visto = set(cur) | set(camino); extra = len(visto) - len(set(camino)); ac = len(set(cur) & set(camino))
        peor += len(visto) != len(camino) + len(cur) - ac
        if extra == 0:
            n0 += 1; S1 = {g for g in H if all((g in q) == (h in q) for q in visto)}; S2 = {g for g in H if all((g in q) == (h in q) for q in camino)}; mal += S1 != S2
print(f'C. hilo base fijo: {n0} casos con sobrecoste 0, {mal} aprenden algo mas; identidad de coste falla {peor} veces')
