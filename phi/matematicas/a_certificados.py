"""Apartado 3, 'Certificados y limites': comprobacion por ordenador en casos pequenos."""
import functools, itertools, math
import numpy as np
rng = np.random.default_rng(3)
def techolog(v, q):
    c, p = 0, 1
    while p < v: p *= q; c += 1
    return c

# --- 1. Certificar una funcion arbitraria: n consultas (arbol de decision optimo, exacto) ---
def coste_certificar(H, f):          # minimo numero de puntos que dejan solo a f
    n = len(f)
    for m in range(n + 1):
        for Q in itertools.combinations(range(n), m):
            if sum(all(h[k] == f[k] for k in Q) for h in H) == 1: return m
for n in (2, 3, 4):
    H = list(itertools.product(range(2), repeat=n)); print(f"todas las funciones {n} puntos -> {{0,1}}: certificar cuesta", {coste_certificar(H, f) for f in H})
print("si el conjunto de llegada tiene 1 solo valor, cuesta", coste_certificar([(0,) * 4], (0,) * 4), "(hipotesis que falta: al menos 2 valores)")
print("PHI-56-58: 30300/300 =", 30300 / 300, "puntos por funcion; exceso 30903-30300 =", 603, "=", 603 / 300, "por funcion (+%.2f %%); resto 31907-30903 =" % (603 / 303), 31907 - 30903, "=", 1004 / 100, "por funcion aleatoria; tabla de las 400 =", 400 * 101)

# --- 2. R(x)=R(y), F distinta <=> F no se escribe como ley(R) ---
ok = 0
for _ in range(3000):
    R = rng.integers(0, 3, 5); F = rng.integers(0, 2, 5)
    choque = any(R[i] == R[j] and F[i] != F[j] for i in range(5) for j in range(5))
    hay = any(all(g[R[i]] == F[i] for i in range(5)) for g in itertools.product(range(2), repeat=3))
    assert choque == (not hay); ok += 1
print(f"factorizacion por R: {ok} casos, equivalencia exacta (es un 'si y solo si')")

# --- 3. Separacion <=> inyectividad; composicion trasladada ---
X = range(5)
fam = {tuple((a * x + b) % 5 for x in X) for a in range(5) for b in range(5)}
for m in range(1, 4):
    buenos = 0
    for Q in itertools.combinations(X, m):
        rho = {f: tuple(f[k] for k in Q) for f in fam}
        iny = len(set(rho.values())) == len(fam); sep = all(any(f[k] != g[k] for k in Q) for f, g in itertools.combinations(fam, 2))
        assert iny == sep; buenos += iny
        if iny:
            inv = {v: f for f, v in rho.items()}
            for f in fam:
                for g in fam: assert inv[rho[tuple(f[g[x]] for x in X)]] == tuple(f[g[x]] for x in X)
    print(f"afines mod 5 ({len(fam)}), Q de {m} puntos: separan {buenos} de {math.comb(5,m)}")
print("tamano de llegada: fuera de la imagen rho^-1 no existe; p.ej. con Q de 3 puntos hay 125 valores y solo 25 son de la familia")

# --- 4. Cota diferencial L_ij ---
viol = violB = ajust = 0; N = 40000; ganaL = ganaSep = 0
for _ in range(N):
    n = 8; ai, aj = rng.integers(0, 4, (2, n)); B = rng.integers(1, 6, n); d = rng.integers(-B, B + 1); obs = rng.random(n) < .5
    D = ((ai - aj) * d).sum(); L = ((ai - aj) * d)[obs].sum() - (abs(ai - aj) * B)[~obs].sum(); viol += L > D
    sep = ((ai - aj) * d)[obs].sum() - ((ai + aj) * B)[~obs].sum(); assert sep <= L; ganaL += L > 0; ganaSep += sep > 0
    d2 = np.where(obs, d, -np.sign(ai - aj) * B); ajust += ((ai - aj) * d2).sum() == L
    d3 = np.where(obs, d, d * 3); violB += L > ((ai - aj) * d3).sum()
print(f"L_ij <= D_ij: {viol} violaciones en {N}; la cota se alcanza en {ajust}/{N}; si B esta mal (3 veces corta): {violB} violaciones")
print(f"decide con L>0: {ganaL/N:.1%} de los pares; con cotas separadas por candidato: {ganaSep/N:.1%}")

# --- 5. Poda contra un incumbente ---
mal_total = mal_parcial = mal_neg = 0
for _ in range(20000):
    c = rng.integers(0, 6, (2, 6)); t = c.cumsum(1); inc = t[0, -1]
    mal_total += any(t[1, k] > inc for k in range(6)) and t[1, -1] < inc            # incumbente COMPLETO
    mal_parcial += any(t[1, k] > t[0, k] for k in range(5)) and t[1, -1] < inc       # incumbente PARCIAL
    c = rng.integers(-3, 6, (2, 6)); t = c.cumsum(1); mal_neg += any(t[1, k] > t[0, -1] for k in range(6)) and t[1, -1] < t[0, -1]
print(f"poda en 20000 casos, veces que mata al mejor: incumbente completo {mal_total}; incumbente parcial {mal_parcial}; con costes negativos {mal_neg}")

# --- 6. U(x), cota log_q, y voraz frente a optimo ---
def optimo(H, q):                    # (peor caso minimo, suma minima de profundidades)
    H = np.array(H); K = H.shape[1]
    masks = [[sum(1 << i for i in range(len(H)) if H[i, k] == y) for y in range(q)] for k in range(K)]
    @functools.lru_cache(None)
    def g(S):
        if S & (S - 1) == 0: return 0, 0
        p = s = 10 ** 9; tam = bin(S).count("1")
        for k in range(K):
            partes = [S & mm for mm in masks[k] if S & mm]
            if len(partes) > 1:
                r = [g(P) for P in partes]; p = min(p, 1 + max(a for a, _ in r)); s = min(s, tam + sum(b for _, b in r))
        return p, s
    return g((1 << len(H)) - 1)
def voraz(H, q):
    H = np.array(H); prof = np.zeros(len(H), int)
    def rec(ids, d):
        if len(ids) == 1: prof[ids[0]] = d; return
        U = [len(ids) ** 2 - sum(int((H[ids, k] == y).sum()) ** 2 for y in range(q)) for k in range(H.shape[1])]
        k = int(np.argmax(U))
        assert U[k] == sum(H[i, k] != H[j, k] for i in ids for j in ids)         # U = pares ORDENADOS separados
        for y in range(q):
            s = ids[H[ids, k] == y]
            if len(s): rec(s, d + 1)
    rec(np.arange(len(H)), 0); return int(prof.max()), int(prof.sum())
n = 8; aguja = [tuple(int(i == j) for j in range(n)) for i in range(n)]
print(f"funciones 'aguja' n={n}: cota techo(log2 {n}) = {techolog(n,2)}, optimo real {optimo(aguja,2)[0]}, voraz {voraz(aguja,2)[0]}")
peor = 0; difm = difp = alc = tot = 0; ej = None
for _ in range(400):
    q = int(rng.integers(2, 4)); H = np.unique(rng.integers(0, q, (rng.integers(6, 11), 6)), axis=0)
    o = optimo(H, q); v = voraz(H, q); tot += 1; assert o[0] >= techolog(len(H), q)
    alc += o[0] == techolog(len(H), q); difp += v[0] > o[0]; difm += v[1] > o[1]
    if v[1] / o[1] > peor: peor = v[1] / o[1]
    if v[0] > o[0] and (ej is None or len(H) < len(ej[0])): ej = (H, q, o, v)
print(f"{tot} familias al azar: el optimo alcanza la cota log en {alc}; el voraz es peor que el optimo en peor caso en {difp} y en media en {difm}; peor cociente de medias {peor:.3f}")
if ej: print("contraejemplo del voraz: q=%d, optimo (peor,suma)=%s, voraz=%s, hipotesis:" % (ej[1], ej[2], ej[3]), ["".join(map(str, r)) for r in ej[0].tolist()])

# --- 7. Conjunto que separa = cobertura de pares; voraz frente a optimo; adaptativo frente a fijo ---
def cubre(H, Q): return len({tuple(h[k] for k in Q) for h in H}) == len(H)
peores = 0; sumaA = sumaF = 0; T = 300
for _ in range(T):
    H = np.unique(rng.integers(0, 2, (10, 9)), axis=0).tolist()
    if not cubre(H, range(9)): continue
    opt = next(m for m in range(10) if any(cubre(H, Q) for Q in itertools.combinations(range(9), m)))
    Q = []; pares = {(i, j) for i in range(len(H)) for j in range(i)}
    while pares:
        k = max(range(9), key=lambda k: sum(H[i][k] != H[j][k] for i, j in pares)); Q.append(k); pares = {(i, j) for i, j in pares if H[i][k] == H[j][k]}
    peores += len(Q) > opt; sumaF += opt; sumaA += optimo(H, 2)[0]
print(f"cobertura de pares: el voraz usa mas puntos que el optimo en {peores}/{T}; tamano fijo optimo medio {sumaF/T:.2f}, adaptativo optimo (peor caso) {sumaA/T:.2f}")
