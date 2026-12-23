"""Comprobacion exhaustiva de los teoremas 2, 3 y 4 de 49.md en tamanos pequenos."""
import itertools as I, math, random
def tau(H, G, k):
    for n in range(1, k + 1):
        for B in I.combinations(range(k), n):
            if all(any(h[b] in G for b in B) for h in H): return n
    return None
def persigue(al, de, H, G, ini=0):
    "acaba para siempre en G bajo todo h? al[s]=acto, de[s][o]=estado siguiente"
    S = len(al)
    for h in H:
        s = ini
        for _ in range(S): s = de[s][h[al[s]]]
        for _ in range(S):
            if h[al[s]] not in G: return False
            s = de[s][h[al[s]]]
    return True
def automatas(k, S):
    f = list(I.product(range(S), repeat=k))
    for al in I.product(range(k), repeat=S):
        for de in I.product(f, repeat=S): yield al, de
if __name__ == '__main__':
    # T2: minimo de estados = numero de golpeo, con familias H cualesquiera (tambien funciones no biyectivas)
    r = random.Random(49); mal = casos = 0; hist = {}
    for k in (2, 3):
        F = list(I.product(range(k), repeat=k)); P = list(I.permutations(range(k)))
        fam = [P, [tuple((a + c) % k for a in range(k)) for c in range(k)]] + [r.sample(F, r.randint(1, 4)) for _ in range(14)]
        for H in fam:
            for m in range(1, k):
                G = set(range(m)); t = tau(H, G, k); casos += 1; hist[t] = hist.get(t, 0) + 1
                for S in (1, 2):
                    hay = any(persigue(al, de, H, G) for al, de in automatas(k, S)); mal += hay != (t is not None and t <= S)
    print('T2 familias', casos, 'reparto de tau', hist, 'desacuerdos', mal)
    # T2 caso k=3 m=1, tau=3: con 3 estados existe, y todas las que lo logran se quedan al acertar (T3)
    P = list(I.permutations(range(3))); n = q = 0
    for al in I.permutations(range(3)):
        for de in I.product(list(I.product(range(3), repeat=3)), repeat=3):
            if persigue(al, de, P, {0}): n += 1; q += all(de[s][0] == s for s in range(3))
    print('T3 k=3 m=1 S=3: maquinas que persiguen', n, 'de', 27 ** 3 * 6, '; se quedan al acertar', q)
    # T4: reflejo puro a'=f(o)
    for k in (2, 3, 4, 5):
        P = list(I.permutations(range(k))); logra = 0; mejor = 0.
        for f in I.product(range(k), repeat=k):
            for m in range(1, k):
                G = set(range(m)); ok = True
                for h in P:
                    o = 0
                    for _ in range(k): o = h[f[o]]
                    c = [o]; x = h[f[o]]
                    while x != o: c.append(x); x = h[f[x]]
                    if not set(c) <= G: ok = False; break
                logra += ok
        print('T4 k', k, 'reflejos', k ** k, 'logran una meta propia:', logra)
    # T5: leyes con (ultimo acto, ultima salida) que persiguen {0} o {0,1} para k=3, desde todo acto inicial
    for m in (1, 2):
        G = set(range(m)); n = quieto = 0
        for F in I.product(range(3), repeat=9):
            ok = True
            for h in P if len(P[0]) == 3 else I.permutations(range(3)):
                for a in range(3):
                    for _ in range(3): a = F[3 * a + h[a]]
                    for _ in range(3):
                        if h[a] not in G: ok = False
                        a = F[3 * a + h[a]]
                if not ok: break
            if ok: n += 1; quieto += all(F[3 * a + o] == a for a in range(3) for o in G)
        print('T5 k=3 m', m, 'persiguen', n, 'de 19683; quietas', quieto, 'cota', 3 ** (9 - 3 * m))
