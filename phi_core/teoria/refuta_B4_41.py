"""Refuta B4, resultado 41. (1) la auditoria propuesta sum 2^-(q-s) <= 2^-Phi es falsa; (2) la cota vale con CUALQUIER s, el sello no pinta nada;
(3) una memoria NO fiada (arbol correcto en todo H) puede bajar q en A y en B a la vez."""
import itertools as it, math, random
from functools import lru_cache
def sello(h, H, n):
    for t in range(n + 1):
        for S in it.combinations(range(n), t):
            if all(any(g[i] != h[i] for i in S) for g in H if g != h): return t
def arbol(H, n, r, voraz):
    "profundidad de cada h; al azar entre preguntas que parten, o la mas equilibrada"
    d = {}
    def rec(C, p):
        if len(C) == 1: d[C[0]] = p; return
        Q = [i for i in range(n) if 0 < sum(h[i] for h in C) < len(C)]
        i = min(Q, key=lambda i: abs(2 * sum(h[i] for h in C) - len(C))) if voraz else r.choice(Q)
        rec([h for h in C if h[i]], p + 1); rec([h for h in C if not h[i]], p + 1)
    rec(list(H), 0); return d
r = random.Random(0)
K = 4; H = [tuple(int(i == j) for i in range(K)) for j in range(K)]; s = {h: sello(h, H, K) for h in H}
Z = sum(2. ** -s[h] for h in H); q = dict(zip(H, (1, 2, 3, 3)))
print('llaves K=4: sellos', list(s.values()), ' suma 2^-(q-s) =', sum(2. ** (s[h] - q[h]) for h in H), ' limite propuesto 2^-Phi =', 1 / Z)
viola = arb = peor = ambos = tot = 0
for _ in range(3000):
    n = 4; H = r.sample(list(it.product((0, 1), repeat=n)), r.randint(4, 12)); s = {h: sello(h, H, n) for h in H}
    Z = sum(2. ** -s[h] for h in H); q = arbol(H, n, r, 0); tot += 1
    viola += sum(2. ** (s[h] - q[h]) for h in H) > 1 / Z + 1e-9
    f = {h: r.uniform(-3, 9) for h in H}; Zf = sum(2. ** -f[h] for h in H)   # numeros al azar en lugar del sello
    arb += sum(2. ** -f[h] / Zf * (q[h] - f[h]) for h in H) >= math.log2(Zf) - 1e-9
    v = arbol(H, n, r, 1); A = H[:len(H) // 2]; B = H[len(H) // 2:]
    ambos += all(sum(v[h] for h in P) < sum(q[h] for h in P) for P in (A, B))
print(f'{tot} clases: la auditoria falla en {viola}; T2 con numeros al azar en vez del sello se cumple en {arb}; pasar de un arbol correcto a otro correcto mejora A y B a la vez en {ambos}')
