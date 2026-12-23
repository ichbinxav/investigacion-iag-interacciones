"""11. Enchufe: de leyes guardadas (arboles de tuplas) a piezas y fabricas, con la cuenta exacta de cada piso. sube() son 20 lineas."""
import itertools as it, math
def tam(t): return 1 + sum(map(tam, t[1:])) if isinstance(t, tuple) and t[0] != '?' else 1
def mcg(s, t, M):
    if s == t and '?' not in str(s): return s
    if isinstance(s, tuple) and isinstance(t, tuple) and s[0] == t[0] != '?' and len(s) == len(t): return (s[0],) + tuple(mcg(a, b, M) for a, b in zip(s[1:], t[1:]))
    return M.setdefault((s, t), ('?', len(M)))
def cabe(p, t, M):
    if isinstance(p, tuple) and p[0] == '?': return M.setdefault(p, t) == t
    return cabe2(p, t, M) if isinstance(p, tuple) and isinstance(t, tuple) else p == t
def cabe2(p, t, M): return p[0] == t[0] and len(p) == len(t) and all(cabe(a, b, M) for a, b in zip(p[1:], t[1:]))
def fijo(t): return 0 if isinstance(t, tuple) and t[0] == '?' else 1 + sum(map(fijo, t[1:])) if isinstance(t, tuple) else 1
def sube(leyes, c=4., r=6., d=4., tope=300):
    "piezas y fabricas que salen a cuenta: [(pieza, madre o None, usos, bits que aporta)]"
    C = set(leyes); N = max(map(tam, C)); F = set()
    for _ in range(math.ceil(math.log2(N + 1))):                       # teorema 1: no hacen falta mas rondas
        Q = {mcg(a, b, {}) for a, b in it.combinations(sorted(C | F, key=str)[:tope], 2)} - C - F
        if not Q: break
        F |= set(sorted(Q, key=lambda t: (-fijo(t), str(t)))[:max(0, tope - len(F))])
    F = [f for f in F if c * fijo(f) > r]; T = F + list(leyes); s = [c * fijo(f) - r for f in F]
    B = [[i for i, f in enumerate(F) if f != t and cabe(f, t, {})] for t in T]; S = set()
    def G(S): return sum(max([0.] + [s[i] for i in B[x] if i in S]) for x in [*S, *range(len(F), len(T))]) - sum(s[i] + r + d for i in S)
    g = 0.
    while True:                                                         # poner o quitar la que mas ahorre, hasta que nada mejore
        b = max(((G(S ^ {i}), i) for i in range(len(F))), default=(0., 0))
        if b[0] <= g + 1e-9: break
        g = b[0]; S ^= {b[1]}
    m = {x: max((i for i in B[x] if i in S), key=lambda i: s[i], default=None) for x in [*S, *range(len(F), len(T))]}
    return sorted([(F[i], None if m[i] is None else F[m[i]], list(m.values()).count(i), g - G(S - {i})) for i in S], key=lambda z: -z[3]), g
if __name__ == '__main__':
    L = [('mod', ('+', ('*', a, 'x'), b), n) for n, a, bs in ((7, 2, (1, 3, 4, 5)), (7, 3, (0, 2, 6, 5)), (11, 5, (1, 2, 3, 8))) for b in bs]
    P, g = sube(L)
    for p in P: print(p)
    print('ahorro total', g, '| suma de (usos-1)*(4*fijas-6)-10 =', sum((u - 1) * (4 * fijo(f) - 6) - 10 for f, _, u, _ in P))
