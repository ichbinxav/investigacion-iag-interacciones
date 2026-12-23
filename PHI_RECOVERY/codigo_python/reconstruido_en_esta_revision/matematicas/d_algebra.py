"""PHI-22 y apartado 3, 'Algebra, recursion y busqueda' (sin circuitos)."""
import itertools, math
from fractions import Fraction as Fr
import numpy as np
rng = np.random.default_rng(4)

# PHI-22: sistema binario compatible de rango r -> 2^(n-r) soluciones (Rouche-Capelli sobre GF(2)), exhaustivo
def rango2(f):
    f = list(f); r = 0
    while f:
        p = f.pop()
        if p: r += 1; b = p & -p; f = [x ^ p if x & b else x for x in f]
    return r
tot = comp = 0
for n in (1, 2, 3):
    for m in (1, 2, 3):
        for A in itertools.product(range(2 ** n), repeat=m):
            r = rango2(A); sols = {}
            for x in range(2 ** n):
                b = tuple(bin(a & x).count("1") & 1 for a in A); sols[b] = sols.get(b, 0) + 1
            for b in itertools.product((0, 1), repeat=m):
                tot += 1; k = sols.get(b, 0); comp += k > 0; assert k in (0, 2 ** (n - r))
                assert (k > 0) == (rango2([a | bb << n for a, bb in zip(A, b)]) == r)
print(f"PHI-22: {tot} sistemas (n,m<=3), {comp} compatibles, todos con 2^(n-r) soluciones; {tot-comp} incompatibles (0)")

# Composicion afin, en los dos sistemas de coordenadas
for p in (4, 5, 7):                  # 4 no es primo: basta un anillo
    for a, b, c, d in itertools.product(range(p), repeat=4):
        u, v, s, t = b, (a + b) % p, d, (c + d) % p
        for x in range(p): assert (a * ((c * x + d) % p) + b) % p == ((a * c) * x + b + a * d) % p
        assert (a * d + b) % p == (u + (v - u) * s) % p and (a * (c + d) + b) % p == (u + (v - u) * t) % p
print("composicion afin: exhaustiva en Z_4, Z_5, Z_7 (f despues de g); PHI-59-61: 42^2+28^2 =", 42 ** 2 + 28 ** 2)

# Prony / Berlekamp-Massey con aritmetica exacta
def resuelve(M, y):
    n = len(M); M = [list(map(Fr, r)) + [Fr(v)] for r, v in zip(M, y)]
    for i in range(n):
        p = next((r for r in range(i, n) if M[r][i] != 0), None)
        if p is None: return None
        M[i], M[p] = M[p], M[i]; M[i] = [v / M[i][i] for v in M[i]]
        for r in range(n):
            if r != i and M[r][i] != 0: M[r] = [x - M[r][i] * z for x, z in zip(M[r], M[i])]
    return [r[-1] for r in M]
ok = 0; N = 0
for k in (1, 2, 3, 4):
    for _ in range(150):
        a = rng.choice(np.arange(-6, 7), k, replace=False).tolist(); u = [int(z) for z in rng.choice([-3, -2, -1, 1, 2, 3], k)]
        s = [sum(ui * ai ** t for ui, ai in zip(u, a)) for t in range(2 * k + 8)]
        c = resuelve([[s[i + j] for j in range(k)] for i in range(k)], s[k:2 * k]); N += 1
        ok += c is not None and all(sum(c[j] * s[t + j] for j in range(k)) == s[t + k] for t in range(k + 8))
print(f"Prony: 2k observaciones, exactas y k CONOCIDO: {ok}/{N} recuperadas (k=1..4)")
print("degenerados: a repetido ->", resuelve([[2, 4], [4, 8]], [8, 16]), "(Hankel singular); un peso nulo da lo mismo")
# k desconocido: con 2k datos cualquier cosa encaja
falsos = 0
for _ in range(1000):
    s = [int(z) for z in rng.integers(1, 30, 5)]; c = resuelve([[s[0], s[1]], [s[1], s[2]]], s[2:4])
    falsos += c is not None and c[0] * s[2] + c[1] * s[3] != s[4]
print(f"k desconocido: 4 numeros AL AZAR admiten siempre una recurrencia de orden 2; el 5.o la desmiente en {falsos}/1000")
print("  ruido relativo en los datos -> error relativo a 5 pasos vista (k=2, mediana de 400):")
for par in ((1.0, 0.5), (1.0, 0.95)):
    fila = []
    for sig in (1e-10, 1e-6, 1e-4, 1e-2):
        e = []
        for _ in range(400):
            s = np.array([par[0] ** t + par[1] ** t for t in range(9)]); y = s * (1 + sig * rng.normal(size=9))
            c = np.linalg.solve([[y[0], y[1]], [y[1], y[2]]], y[2:4]); z = list(y[2:4])
            for t in range(5): z.append(c[0] * z[-2] + c[1] * z[-1])
            e.append(abs(z[-1] - s[8]) / s[8])
        fila.append(f"{sig:.0e}->{np.median(e):.1e}")
    print("   bases", par, "; ".join(fila))

# Diferencias finitas
for d in range(6):
    for _ in range(50):
        c = [int(z) for z in rng.integers(-9, 10, d + 1)]; y = [sum(ci * x ** i for i, ci in enumerate(c)) for x in range(d + 8)]
        for _ in range(d + 1): y = [b - a for a, b in zip(y, y[1:])]
        assert not any(y)
p = 5; y = [int(z) for z in rng.integers(0, p, p)] * 3
for _ in range(p): y = [(b - a) % p for a, b in zip(y, y[1:])]
print("diferencias de orden d+1 anulan grado d: bien (paso constante). Ojo: modulo 5, CUALQUIER funcion se anula con orden 5 (no informa):", not any(y))

# Periodicidad: puntos con cola
mal = bien = colas = 0
for _ in range(400):
    f = rng.integers(0, 12, 12)
    for x0 in range(12):
        vis = {}; x = x0; t = 0; orb = []
        while x not in vis: vis[x] = t; orb.append(x); x = int(f[x]); t += 1
        mu, lam = vis[x], t - vis[x]; colas += mu > 0
        x = x0
        for k in range(40):
            if mu == 0: assert orb[k % lam] == x
            else: mal += orb[k % lam] != x
            assert orb[k if k < mu else mu + (k - mu) % lam] == x; bien += 1; x = int(f[x])
print(f"periodicidad: exacta si f^p(x)=x; {colas/4800:.0%} de los puntos de funciones al azar NO cumplen esa hipotesis (tienen cola) y ahi la regla sin cola falla {mal} veces; con cola incluida, 0 fallos en {bien}")

# Duplicacion: cuantas composiciones y cuanto cuesta de verdad
def pot(f, t):
    r = None; c = 0; b = f
    while t:
        if t & 1:
            if r is None: r = b
            else: r = b[r]; c += 1
        t >>= 1
        if t: b = b[b]; c += 1
    return r, c
f = rng.integers(0, 50, 50); g = np.arange(50); mx = 0
for t in range(1, 1500):
    g = f[g]; r, c = pot(f, t); assert (r == g).all() and c <= 2 * math.floor(math.log2(t)); mx = max(mx, c)
print("duplicacion: correcta hasta t=1500, composiciones <= 2*piso(log2 t), maximo", mx)
print("coste fisico: tabla de M estados -> M lecturas por composicion; un solo punto x a t pasos cuesta t. Compensa solo si t > ~1,5*M*log2 t:")
for M in (100, 1009, 10 ** 6): print(f"   M={M}: a partir de t ~ {next(t for t in (int(1.02**i) + 1 for i in range(2000)) if t > 1.5 * M * math.log2(t))}")
print("   numeros enteros: 3^t ocupa", [f"t={t}: {(3**t).bit_length()} bits" for t in (100, 1000, 10000)], "-> el coste en bits no es log t")

# Cadenas de adicion: longitud minima exacta (profundizacion iterativa)
def minima(n):
    L = math.ceil(math.log2(n)) if n > 1 else 0
    def dfs(ch, lim):
        if ch[-1] == n: return True
        if len(ch) - 1 >= lim or ch[-1] << (lim - len(ch) + 1) < n: return False
        for i in range(len(ch) - 1, -1, -1):
            for j in range(i, -1, -1):
                s = ch[i] + ch[j]
                if s <= ch[-1]: break
                if s <= n and dfs(ch + [s], lim): return True
        return False
    while not dfs([1], L): L += 1
    return L
l = {n: minima(n) for n in range(1, 257)}; cota = {n: math.ceil(math.log2(n)) for n in l}; binr = {n: n.bit_length() - 1 + bin(n).count("1") - 1 for n in l}
mejor = {n: n.bit_length() - 1 + math.ceil(math.log2(bin(n).count("1"))) for n in l}
assert all(l[n] >= mejor[n] >= cota[n] for n in l)
print(f"cadenas de adicion n<=256: cota log2 valida siempre, exacta en {sum(l[n]==cota[n] for n in l)}/256; piso(log2 n)+techo(log2 unos(n)) (Knuth-Stolarsky) exacta en {sum(l[n]==mejor[n] for n in l)}/256; sumas: cota {sum(cota.values())}, K-S {sum(mejor.values())}, optimo {sum(l.values())}, binario {sum(binr.values())}")
