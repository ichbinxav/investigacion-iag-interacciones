"""Novedad de una pieza frente a lo que ya se podia componer (57.md, T5). No esta conectado a PHI CORE."""
def novedad(p, viejos, D, tope):
    """viejos: (coste, conducta) de menor a mayor coste. D: entradas donde comparar.
    Devuelve (coste, casos que lo prueban, conducta vieja que la iguala o None). Con None, el coste es una cota inferior."""
    S = []; ult = 0
    for c, f in viejos:
        if c > tope: return tope + 1, S, None
        ult = c
        if any(f(x) != p(x) for x in S): continue
        w = next((x for x in D if f(x) != p(x)), None)
        if w is None: return c, S, f
        S.append(w)
    return ult + 1, S, None
def valor(usos, nov): return usos * (max(1, nov) - 1)      # techo de lineas ahorradas (T1)
def sobra(coste_max, b, N): return N >= sum(b ** j for j in range(2, coste_max + 1))   # T4: ninguna meta sale antes
if __name__ == '__main__':
    import itertools as it, random
    G = [(1, 2, 3, 4, 0), (1, 0, 2, 3, 4)]; d = {tuple(range(5)): 0}; q = list(d)
    for f in q:
        for g in G:
            h = tuple(g[x] for x in f)
            if h not in d: d[h] = d[f] + 1; q.append(h)
    V = [(d[f], f.__getitem__) for f in q]; n = 0
    for p in q:
        c, S, f = novedad(p.__getitem__, V, range(5), 99); assert c == d[p] and f and min(d[h] for h in q if all(h[x] == p[x] for x in S)) == c; n += 1
        if d[p] > 3: c, S, f = novedad(p.__getitem__, V, range(5), 3); assert c == 4 and f is None
    print('correcto en', n, 'piezas')
