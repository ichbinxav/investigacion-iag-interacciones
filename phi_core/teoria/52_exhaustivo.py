"""52. Comprobaciones exhaustivas en catalogos pequenos de leyes de si/no (cada ley es un entero de m bits).
Arbol: una ley (int) o una pareja (izq, der). Un grupo sobrevive a unos datos si, en cada pregunta vista, alguna de sus leyes da la respuesta vista."""
import itertools as I, sys, random
def hojas(t): return (t,) if isinstance(t, int) else hojas(t[0]) + hojas(t[1])
def nodos(t): return [t] if isinstance(t, int) else [t] + nodos(t[0]) + nodos(t[1])
def arboles(L):
    "todos los arboles binarios sin orden con las hojas L"
    if len(L) == 1: yield L[0]; return
    a, r = L[0], L[1:]
    for k in range(len(r)):
        for S in I.combinations(r, k):
            R = tuple(x for x in r if x not in S)
            for i in arboles((a,) + S):
                for d in arboles(R): yield (i, d)
def testigos(h, G, m):
    "mascara de preguntas donde la respuesta de h no la da nadie de G"
    y = o = (1 << m) - 1
    z = 0
    for g in G: y &= g; z |= g
    return (y & ~h) | (~z & h & o)          # todos 1 y h 0, o todos 0 y h 1
def w(h, G, m): return bin(testigos(h, G, m)).count('1')
def busca(t, vistos, h, m):
    "busqueda real: numero de nodos examinados"
    c = 1
    if testigos(h, hojas(t), m) & vistos: return c
    return c if isinstance(t, int) else c + busca(t[0], vistos, h, m) + busca(t[1], vistos, h, m)
def coste(t, H, m, q): return 1 + 2 * sum(q ** w(h, hojas(n), m) for n in nodos(t) if not isinstance(n, int) for h in H) / len(H)
def giros(t):
    "todos los arboles a un giro, con el grupo que sale y el que entra"
    if isinstance(t, int): return
    for a, c in (t, t[::-1]):
        if not isinstance(a, int):
            for x, y in (a, a[::-1]): yield ((x, c), y), hojas(a), hojas(x) + hojas(c)
    for s, ab, ac in giros(t[0]): yield (s, t[1]), ab, ac
    for s, ab, ac in giros(t[1]): yield (t[0], s), ab, ac
def canon(t): return t if isinstance(t, int) else tuple(sorted(map(canon, t), key=repr))
def desvios(t, m):
    "suma sobre leyes h y hermanos G de su camino, de los testigos; y equilibrio alfa del arbol"
    if isinstance(t, int): return 0, .5
    A, B = hojas(t[0]), hojas(t[1]); a, x = desvios(t[0], m); b, y = desvios(t[1], m)
    return a + b + sum(w(h, A, m) for h in B) + sum(w(h, B, m) for h in A), min(x, y, min(len(A), len(B)) / (len(A) + len(B)))
if __name__ == '__main__':
    # 1 formula del coste y monotonia; 2 giro = un termino
    n = g = 0
    for m, N in ((2, 3), (2, 4), (3, 3), (3, 4)):
        for H in I.combinations(range(1 << m), N):
            for t in arboles(H):
                for q in (.3, .8):
                    d = sum(q ** (m - bin(v).count('1')) * (1 - q) ** bin(v).count('1') * busca(t, v, h, m) for v in range(1 << m) for h in H) / N
                    assert abs(d - coste(t, H, m, q)) < 1e-9; n += 1
                    for s, ab, ac in giros(t):
                        dif = 2 * sum(q ** w(h, ac, m) - q ** w(h, ab, m) for h in H) / N
                        assert abs(coste(s, H, m, q) - coste(t, H, m, q) - dif) < 1e-9; g += 1
    print('formula del coste:', n, 'casos, 0 fallos. Giro de un solo termino:', g, 'giros, 0 fallos')
    # 3 presupuesto de testigos
    n = 0; pe = 0
    for m, N in ((2, 2), (2, 3), (2, 4), (3, 4), (3, 5), (3, 6), (4, 4)):
        for H in I.combinations(range(1 << m), N):
            for t in arboles(H):
                s, a = desvios(t, m); r = s / (N * m) / ((1 - a) / a); assert r <= 1 + 1e-12, (H, t); pe = max(pe, r); n += 1
    print('presupuesto:', n, 'arboles, 0 fallos, maximo usado / permitido =', round(pe, 3))
    # 4 forma de bloques, D=2, m=4: gana entre todos? desvios y supervivientes totales
    m = 4; bl = [(3 * a) | (12 * b) for a in (0, 1) for b in (0, 1)]; tb = ((bl[0], bl[2]), (bl[1], bl[3]))
    def total(t, H, q): return sum(q ** w(h, hojas(n), m) for n in nodos(t) for h in H) / len(H)
    def sube(t, q):
        if isinstance(t, int): return 0
        A, B = hojas(t[0]), hojas(t[1]); return sube(t[0], q) + sube(t[1], q) + (sum(q ** w(h, A, m) for h in B) + sum(q ** w(h, B, m) for h in A)) / 4
    for q in (.1, .3, .5, .7, .9, .97):
        T = [((a, b), (c, d)) for H in I.combinations(range(16), 4) for a, b, c, d in (H, (H[0], H[2], H[1], H[3]), (H[0], H[3], H[1], H[2]))]
        x = min(T, key=lambda t: sube(t, q)); y = min(T, key=lambda t: total(t, hojas(t), q))
        print('q', q, 'desvios bloques', round(sube(tb, q), 4), 'mejor', round(sube(x, q), 4), '| nodos vivos bloques', round(total(tb, bl, q), 4), 'mejor', round(total(y, hojas(y), q), 4), y)
    # 5 atascos: arboles sin ningun giro que mejore y que no son los mejores
    r = random.Random(0); peor = (1, None); at = tot = cat = 0
    for m, N, K in ((3, 5, None), (4, 5, 150), (5, 6, 12)):
        C = list(I.combinations(range(1 << m), N)) if K is None else [tuple(sorted(r.sample(range(1 << m), N))) for _ in range(K)]
        for H in C:
            for q in (.5,):
                me = {}
                def gr(G):
                    G = tuple(sorted(G))
                    if G not in me: me[G] = sum(q ** w(h, G, m) for h in H) / N
                    return me[G]
                def co(t): return sum(gr(hojas(x)) for x in nodos(t) if not isinstance(x, int))
                T = list(arboles(H)); V = [co(t) for t in T]; b = min(V); cat += 1
                for t, v in zip(T, V):
                    tot += 1
                    if v > b + 1e-12 and all(gr(ac) >= gr(ab) - 1e-12 for _, ab, ac in giros(t)):
                        at += 1
                        if (1 + 2 * v) / (1 + 2 * b) > peor[0]: peor = ((1 + 2 * v) / (1 + 2 * b), (H, m, t))
    print('atascos:', at, 'de', tot, 'arboles en', cat, 'catalogos; peor coste/optimo', peor)
