"""33: (1) 'divide por 2^k como mucho' es falso sin los +1; (2) la regla C < p*D rechaza pistas que no cuestan nada."""
from functools import lru_cache
def todo(nx):
    F = 1 << nx; uno = [sum(1 << f for f in range(F) if f >> x & 1) for x in range(nx)]
    @lru_cache(None)
    def D(S):
        if S & (S - 1) == 0: return 0
        return min(1 + max(D(S & u), D(S & ~u)) for u in uno if S & u and S & ~u)
    @lru_cache(None)
    def C(S, g):
        if S == 1 << g: return 0
        return min(1 + C(S & (u if g_en(g, u) else ~u), g) for u in uno if S & u and S & ~u and (S & (u if g_en(g, u) else ~u)) != S)
    g_en = lambda g, u: bool(u >> g & 1)
    @lru_cache(None)
    def V(S, g):
        "peor coste TOTAL si se sigue un certificado minimo de g y, al fallar, se aprovecha lo ya respondido"
        if S == 1 << g: return 0
        m = 99
        for u in uno:
            if not (S & u and S & ~u): continue
            si = S & (u if g_en(g, u) else ~u)
            if 1 + C(si, g) == C(S, g): m = min(m, 1 + max(V(si, g), D(S ^ si)))
        return m
    n = gratis = peor = razon = lis = 0
    for S in range(1, 1 << F):
        if S & (S - 1) == 0: continue
        d = D(S); lis += 1; T = (S - 1) & S; mj = 99
        while T:
            mj = min(mj, max(D(T), D(S ^ T))); T = (T - 1) & S
        razon += d > 2 * mj
        for g in range(F):
            if S >> g & 1:
                c = C(S, g); n += 1; gratis += c < d and V(S, g) <= d; peor += c < d
    print(f'puntos {nx}: listas {lis}; un bit mas que divide D por 2 en {razon}; pares (lista, pista) {n}, con C<D {peor}, y de esos sin coste extra en el peor caso aunque la pista sea falsa {gratis}')
todo(3)
