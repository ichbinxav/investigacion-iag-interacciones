"""Teorema 1 de 39.md, comprobado en pequeno. f(a x)=d[a][f(x)], f(vacio)=0 (copia 'cola', m valores, 2 letras).
Primer choque de la hipotesis 'cabo' (f(x)=g(xn,f(x sin la ultima))) y 'centro' (f(x)=g(x1,xn,f(x sin puntas))), EXACTO:
f(x) solo depende de la funcion phi_x=d[x1]o...od[xn]; basta la palabra mas corta de cada phi (el monoide es finito)."""
import itertools as I, sys, random, time
def monoide(d, m):
    e = tuple(range(m)); L = {e: 0}; F = [e]
    while F:
        G = []
        for p in F:
            for a in d:
                q = tuple(p[a[y]] for y in range(m))
                if q not in L: L[q] = L[p] + 1; G.append(q)
        F = G
    return L
def choque(d, m):
    L = monoide(d, m); r = {}
    for tipo in ('cabo', 'centro'):
        V = {}                                    # clave -> {valor: longitud minima}
        for p, l in L.items():
            if tipo == 'cabo': S = [((b, p[0]), p[d[b][0]], l + 1) for b in range(len(d))]
            else: S = [((a, b, p[0]), d[a][p[d[b][0]]], l + 2) for a in range(len(d)) for b in range(len(d))]
            for k, v, n in S: w = V.setdefault(k, {}); w[v] = min(w.get(v, 999), n)
        c = [sorted(w.values())[1] for w in V.values() if len(w) > 1]; r[tipo] = min(c) if c else None
    return r
def bruto(d, m, tipo, N):
    f = {(): 0}
    for n in range(1, N + 1):
        for x in I.product(range(len(d)), repeat=n): f[x] = d[x[0]][f[x[1:]]]
    T = {}
    for x in sorted(f, key=len):
        if len(x) < (1 if tipo == 'cabo' else 2): continue
        k = (x[-1], f[x[:-1]]) if tipo == 'cabo' else (x[0], x[-1], f[x[1:-1]])
        if T.setdefault(k, f[x]) != f[x]: return len(x)
    return None
if __name__ == '__main__':
    r = random.Random(39); mal = 0
    for _ in range(150):
        m = r.choice([2, 3]); d = [tuple(r.randrange(m) for _ in range(m)) for _ in range(2)]; c = choque(d, m)
        for t in c:
            b = bruto(d, m, t, 8); mal += b != (c[t] if c[t] and c[t] <= 8 else None)
    print('calculo exacto frente a fuerza bruta: 300 comparaciones, discrepancias', mal)
    for m in (2, 3, 4, 5):
        F = list(I.product(range(m), repeat=m)); t0 = time.time(); n = 0; H = {'cabo': {}, 'centro': {}}; ej = {}
        G = I.product(F, F) if m < 4 else iter(lambda: (r.choice(F), r.choice(F)), None)
        for d in G:
            if m >= 4 and time.time() - t0 > 9: break
            n += 1
            for t, c in choque(d, m).items():
                H[t][c] = H[t].get(c, 0) + 1
                if c and c > ej.get(t, (0,))[0]: ej[t] = (c, d)
        print(f'm={m} mundos={n}', 'todos' if m < 4 else 'al azar', '| cotas: cabo', 2 * m - 1, 'centro', 2 * m * m + 2 * m - 1)
        for t in H: print('  ', t, dict(sorted(H[t].items(), key=lambda z: z[0] or 99)), 'peor', ej.get(t))
