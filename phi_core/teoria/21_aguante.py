"""21. Aguante de un plan = rutas de vuelta sin parejas en comun desde el peor aterrizaje. Compara el flujo con la busqueda bruta de conjuntos de mentiras.
Todas las leyes de 4 estados y 2 entradas, y todos los planes simples de s0 a la meta."""
import itertools, collections
n, b, G = 4, 2, 3
def llega(w, s):
    v = {s}; P = [s]
    while P:
        x = P.pop()
        if x == G: return True
        for u in range(b):
            y = w[x * b + u]
            if y not in v: v.add(y); P.append(y)
    return False
def corte(f, s, q, fijas):
    "rutas de s a la meta sin parejas en comun, sin usar q; las parejas ya recorridas no se pueden cortar"
    if s == G: return 99
    C = collections.Counter()
    for c in range(n * b - b):
        if c != q: C[c // b, f[c]] += 99 if c in fijas else 1
    r = 0
    while r < 99:
        pad = {s: None}; Q = [s]
        for x in Q:
            for y in range(n):
                if y not in pad and C[x, y] > 0: pad[y] = x; Q.append(y)
        if G not in pad: return r
        y = G
        while pad[y] is not None: C[pad[y], y] -= 1; C[y, pad[y]] += 1; y = pad[y]
        r += 1
    return 99
def caminos(f, s, p, v):
    if s == G: yield p; return
    for u in range(b):
        y = f[s * b + u]
        if y not in v: yield from caminos(f, y, p + [s * b + u], v | {y})
t = mal = 0; h = collections.Counter(); N = n * b - b
for f in itertools.product(range(n), repeat=N):
    for p in caminos(f, 0, [], {0}):
        a = min(corte(f, x, q, p[:i]) for i, q in enumerate(p) for x in range(n) if x != f[q])
        m = 99                                          # menor mundo que deja tirado a quien sigue p, menos 1
        for i, q in enumerate(p):
            libres = [c for c in range(N) if c != q and c not in p[:i]]
            for x in range(n):
                if x == f[q] or x == G: continue
                for j in range(len(libres) + 1):
                    if j >= m: break
                    if any(not llega([dict(zip(C, V)).get(c, x if c == q else f[c]) for c in range(N)], x) for C in itertools.combinations(libres, j) for V in itertools.product(range(n), repeat=j)): m = j; break
        t += 1; mal += a != m; h[a] += 1
print(f'{t} parejas (ley, plan), {mal} fallos; reparto del aguante {dict(sorted(h.items()))}')
