"""32, T3b: con un conjunto FINITO de planes (longitud <= L, como dice su definicion), zanjar todos los pares a->b no zanja las secuencias."""
import itertools
S, L = 3, 2; PL = [w for k in range(L + 1) for w in itertools.product((0, 1), repeat=k)]
def va(T, a, w):
    R = [a]
    for u in w: R.append(T[2 * R[-1] + u])
    return R
leyes = [T for T in itertools.product(range(S), repeat=2 * S)]
def zanjada(H, logra):
    c = [sum(logra(h, w) for h in H) for w in PL]; return max(c) in (0, len(H))
def sec(h, w, b, c):
    R = va(h, 0, w); return R[-1] == c and b in R
par = {h: tuple(tuple(va(h, a, w)[-1] for w in PL) for a in range(S)) for h in leyes}
n = mal = 0; ej = None
for h, k in itertools.combinations(leyes, 2):
    ok = True
    for a in range(S):
        for b in range(S):
            c = [(par[h][a][i] == b) + (par[k][a][i] == b) for i in range(len(PL))]
            if max(c) == 1: ok = False; break
        if not ok: break
    if not ok: continue
    n += 1
    for b, c in itertools.permutations(range(S), 2):
        if not zanjada((h, k), lambda T, w: sec(T, w, b, c)): mal += 1; ej = ej or (h, k, b, c); break
print('parejas con todos los pares zanjados', n, '; con alguna secuencia sin zanjar', mal, '; ejemplo (ley1, ley2, b1, b2)', ej)
