"""Circuitos XOR: |GL(n,2)|, cotas de rango/filas/columnas, proyecciones AP, PQ, puertas por la derecha, PHI-95-101."""
import itertools, math, time
import numpy as np
# matriz = tupla de filas (bits). Puerta por la izquierda: fila_i ^= fila_j
def bfs(raices, vecinos):
    d = {r: 0 for r in raices}; fr = list(raices); k = 0
    while fr:
        k += 1; nu = []
        for a in fr:
            for b in vecinos(a):
                if b not in d: d[b] = k; nu.append(b)
        fr = nu
    return d
def ops(n): return [(i, j) for i in range(n) for j in range(n) if i != j]
def izq(n):
    O = ops(n)
    return lambda a: [a[:i] + (a[i] ^ a[j],) + a[i + 1:] for i, j in O]
def traspuesta(a, n): return tuple(sum((a[i] >> j & 1) << i for i in range(n)) for j in range(n))
def rango(f):
    f = list(f); r = 0
    while f:
        p = f.pop()
        if p: b = p & -p; r += 1; f = [x ^ p if x & b else x for x in f]
    return r
def proyecta(a, cols): return tuple(sum((r >> c & 1) << k for k, c in enumerate(cols)) for r in a)
def por(a, P):                       # A*P, P = tupla de filas
    out = []
    for r in a:
        s = 0; j = 0
        while r:
            if r & 1: s ^= P[j]
            r >>= 1; j += 1
        out.append(s)
    return tuple(out)

def gauss(a, n, modo):
    """Numero de XOR de Gauss-Jordan (varias maneras de arreglar un pivote nulo)."""
    a = list(a); c = 0
    if modo.startswith("abajo"):
        for k in range(n):
            if not a[k] >> k & 1:
                p = next(r for r in range(k + 1, n) if a[r] >> k & 1)
                if "cambio" in modo: a[k], a[p] = a[p], a[k]; c += 3
                else: a[k] ^= a[p]; c += 1
            for r in range(k + 1, n):
                if a[r] >> k & 1: a[r] ^= a[k]; c += 1
        for k in range(n - 1, -1, -1):
            for r in range(k):
                if a[r] >> k & 1: a[r] ^= a[k]; c += 1
    else:
        for k in range(n):
            if not a[k] >> k & 1:
                p = next(r for r in range(k + 1, n) if a[r] >> k & 1)
                if "cambio" in modo: a[k], a[p] = a[p], a[k]; c += 3
                else: a[k] ^= a[p]; c += 1
            for r in range(n):
                if r != k and a[r] >> k & 1: a[r] ^= a[k]; c += 1
    assert all(a[i] == 1 << i for i in range(n)); return c

for n in (2, 3, 4):
    I = tuple(1 << i for i in range(n)); t = time.perf_counter(); d = bfs([I], izq(n)); t = time.perf_counter() - t
    assert len(d) == math.prod(2 ** n - 2 ** k for k in range(n))
    print(f"\nGL({n},2): {len(d)} estados = formula; transiciones del mapa {len(d)*n*(n-1)}; suma de distancias {sum(d.values())}, maxima {max(d.values())}; {t*1e3:.0f} ms")
    fila = lambda a: sum(a[i] != I[i] for i in range(n)); col = lambda a: fila(traspuesta(a, n)); ran = lambda a: rango([a[i] ^ I[i] for i in range(n)])
    hs = {"rango": 0, "filas": 0, "max(rango,filas)": 0, "max(filas,columnas)": 0}; exactas = dict.fromkeys(hs, 0)
    for a, dd in d.items():
        r, f, c = ran(a), fila(a), col(a); assert r <= f <= dd and c <= dd and r <= c and d[traspuesta(a, n)] == dd
        for k, h in zip(hs, (r, f, max(r, f), max(f, c))): hs[k] += h; exactas[k] += h == dd
    N = len(d); print("  medias:", {k: round(v / N, 3) for k, v in hs.items()}, "distancia real", round(sum(d.values()) / N, 3), "| exactas:", {k: f"{v/N:.0%}" for k, v in exactas.items()})
    print("  rango <= filas SIEMPRE (la cota de rango sobra).  Gauss total:", {m: sum(gauss(a, n, m) for a in d) for m in ("abajo+suma", "abajo+cambio", "jordan+suma", "jordan+cambio")})
    if n == 3:
        G = list(d); print("  rank(AB-I)<=rank(A-I)+rank(B-I):", all(ran(por(a, b)) <= ran(a) + ran(b) for a in G for b in G), "| rango de una puerta E:", rango((3, 2, 4)), " rango de E-I:", ran((3, 2, 4)))
    if n >= 3:
        # proyecciones a pares de columnas, y a TODOS los subespacios de dimension 2
        def tabla(P): return bfs([P], izq(n))
        pares = list(itertools.combinations(range(n), 2)); tab = {c: tabla(proyecta(I, c)) for c in pares}
        print("  estados por proyeccion:", {len(v) for v in tab.values()}, "x", len(pares), "=", sum(map(len, tab.values())))
        mejor_pre = {c: {} for c in pares}
        for a, dd in d.items():
            for c in pares:
                p = proyecta(a, c); mejor_pre[c][p] = min(mejor_pre[c].get(p, 99), dd)
        assert all(mejor_pre[c] == tab[c] for c in pares)
        print("  d_P(AP) <= d(A) siempre; ademas d_P(AP) = min{d(B): BP=AP} (igualdad comprobada)")
        # P y PQ
        Q = [(1, 3), (3, 2), (2, 1), (3, 1), (2, 3)]; P = proyecta(I, (0, 1))
        assert all(tabla(por(P, q)) == {por(s, q): v for s, v in tab[(0, 1)].items()} for q in Q); print("  P y PQ (Q invertible): mismas distancias, comprobado con los 5 Q no triviales de GL(2,2)")
        # subespacios de dimension 2: cada uno por una base
        subs = {}
        for u, v in itertools.combinations(range(1, 2 ** n), 2): subs.setdefault(frozenset((u, v, u ^ v)), tuple((u >> i & 1) | (v >> i & 1) << 1 for i in range(n)))
        ts = {P: tabla(P) for P in subs.values()}
        s6 = st = ex6 = ext = 0
        for a, dd in d.items():
            h = max(tab[c][proyecta(a, c)] for c in pares); g = max(ts[P][por(a, P)] for P in ts); assert h <= g <= dd
            s6 += h; st += g; ex6 += h == dd; ext += g == dd
        print(f"  heuristica media: {len(pares)} pares de columnas {s6/N:.3f} (exacta {ex6/N:.0%}); los {len(ts)} subespacios {st/N:.3f} (exacta {ext/N:.0%})")
        # mismas tablas, consultadas tambien con la traspuesta y las inversas (misma distancia)
        def inversa(a):
            a = list(a); b = list(I)
            for k in range(n):
                p = next(r for r in range(k, n) if a[r] >> k & 1); a[k], a[p] = a[p], a[k]; b[k], b[p] = b[p], b[k]
                for r in range(n):
                    if r != k and a[r] >> k & 1: a[r] ^= a[k]; b[r] ^= b[k]
            return tuple(b)
        s4 = ex4 = 0
        for a, dd in d.items():
            ia = inversa(a); vv = (a, traspuesta(a, n), ia, traspuesta(ia, n)); assert all(d[v] == dd for v in vv)
            h = max(tab[c][proyecta(v, c)] for v in vv for c in pares); assert h <= dd; s4 += h; ex4 += h == dd
        print(f"  las mismas {len(pares)} tablas consultadas con A, A^T, A^-1 y A^-T: media {s4/N:.3f} (exacta {ex4/N:.0%}), sin mas memoria")
        # puerta por la DERECHA: columna_i ^= columna_j. La proyeccion a columnas deja de ser una dinamica
        def der(a, i, j): return tuple(r ^ ((r >> j & 1) << i) for r in a)
        choques = 0; cs = (0, 1)
        for (i, j) in ops(n):
            im = {}
            for a in d:
                p = proyecta(a, cs); q = proyecta(der(a, i, j), cs)
                if im.setdefault(p, q) != q: choques += 1; break
        # si solo se dejan las puertas visibles dentro de la proyeccion, la 'cota' falla
        vis = bfs([proyecta(I, cs)], lambda s: [der(s, 0, 1), der(s, 1, 0)])
        falla = sum(vis.get(proyecta(a, cs), 99) > dd for a, dd in d.items())
        print(f"  puertas por la DERECHA y proyeccion de columnas: {choques} de {len(ops(n))} puertas no estan definidas en AP; usando solo las visibles la 'cota' supera a la distancia real en {falla}/{N} matrices")
        # remedio: por la derecha hay que proyectar FILAS (PA)
        dd2 = bfs([I], lambda a: [der(a, i, j) for i, j in ops(n)]); assert dd2 == d
        tf = bfs([I[:2]], lambda s: [der(s, i, j) for i, j in ops(n)]); assert all(tf[a[:2]] <= dd for a, dd in d.items()); print("  con puertas por la derecha y proyeccion de FILAS la cota vuelve a ser valida")
print("\nPHI-99-101: 15*14 =", 15 * 14, "estados por proyeccion, C(4,2) =", 6, "| PHI-102-103: C(5,2)*31*30 =", 10 * 31 * 30, "| PHI-95-98: 20160*12 =", 20160 * 12, "| 330504/12 =", 330504 / 12)
