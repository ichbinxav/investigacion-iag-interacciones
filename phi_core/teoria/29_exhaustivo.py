"Comprueba por fuerza bruta los teoremas 1, 2 y 3 de 29.md, sin usar la formula en el lado bruto."
import itertools as it, random, collections
def clases(f): # f: lista de tuplas, una por mando
    return collections.Counter(f)
# --- T1: una cosa v, K mandos, H historias, q valores. Bruto: todo tic posible y cuantos mandos tendrian que escribir v
for K, H, q in ((2,2,3),(3,2,3),(4,2,3),(5,2,2),(6,2,2),(4,3,2)):
    F = list(it.product(range(q), repeat=H)); mal = n = 0; mx = collections.Counter()
    for m in it.product(F, repeat=K):
        c = clases(m)
        for r in range(K):
            bruto = {t for t in F if sum(any(t[h] != a[h] for h in range(H)) for a in m) <= r}
            formula = {t for t, k in c.items() if k >= K - r}
            mal += bruto != formula or len(bruto) > K // (K - r); n += 1; mx[r] = max(mx[r], len(bruto))
    print('T1', dict(K=K, H=H, q=q), 'casos', n, 'fallos', mal, 'max de fisicas vivas por r', dict(mx), 'cota', [K // (K - r) for r in range(K)])
# --- T2: estado visible. S = {0,1}^2, mapas = tuplas de 4 estados. Bruto: todo tic y todo mando posible
S = [(0,0),(0,1),(1,0),(1,1)]; M = list(it.product(range(4), repeat=4)); random.seed(0)
esc = {a: sum(1 << v for v in (0,1) if any(S[a[y]][v] != S[y][v] for y in range(4))) for a in M}
comp = {}
for t in M:
    for a in M: comp.setdefault((t, tuple(a[t[x]] for x in range(4))), set()).add(esc[a])
def bruto(m, r):
    R = set()
    for t in M:
        op = [comp.get((t, x)) for x in m]
        if None in op: continue
        if any(all(sum(w >> v & 1 for w in W) <= r for v in (0,1)) for W in it.product(*op)): R.add(t)
    return R
def formula(m, r, poda=True):
    C = []
    for v in (0,1):
        c = clases([tuple(S[x[i]][v] for i in range(4)) for x in m]); C.append([t for t, k in c.items() if k >= len(m) - r])
    R = {tuple(S.index((p[i], q[i])) for i in range(4)) for p in C[0] for q in C[1]}
    return {t for t in R if all(x[i] == x[j] for x in m for i in range(4) for j in range(4) if t[i] == t[j])} if poda else R
for K, r, N in ((2,1,2500),(3,1,2500),(3,2,2500),(4,2,2500)):
    mal = uni = sin = 0
    for _ in range(N):
        while 1: # mundo verdadero al azar que cumple la hipotesis
            t = random.choice(M); A = [random.choice([a for a in ESC[w]]) for w in random.choices((0,1,2,3), (1,3,3,1), k=K)] if 'ESC' in globals() else None
            if A is None:
                ESC = {w: [a for a in M if esc[a] == w] for w in range(4)}; continue
            if all(sum(esc[a] >> v & 1 for a in A) <= r for v in (0,1)): break
        m = [tuple(a[t[x]] for x in range(4)) for a in A]; b = bruto(m, r); f = formula(m, r)
        mal += b != f or t not in b; uni += len(b) == 1; sin += len(formula(m, r, False)) == 1
    print('T2', dict(K=K, r=r), 'mundos', N, 'fallos', mal, 'tic unico con poda', uni / N, 'sin poda', sin / N)
# --- T3: k pasos sin tocar, con casi todo oculto. Red booleana de n bits, mandos que escriben (leyendo lo que quieran)
mal = n = fuera = ac = 0
for w in range(4000):
    rn = random.Random(w); N = 9; K = rn.choice((3,5,7)); k = rn.randint(1,4)
    P = [rn.sample(range(N), 2) for _ in range(N)]; T = [[rn.random() < .5 for _ in range(4)] for _ in range(N)]
    W = [{j: (rn.randrange(N), rn.random() < .5, rn.random() < .5) for j in rn.sample(range(N), rn.randint(1,2))} for _ in range(K)]
    def tic(x): return [T[j][2 * x[P[j][0]] + x[P[j][1]]] for j in range(N)]
    def corre(x, a):
        for _ in range(k):
            y = tic(x); x = y[:]
            if a is not None:
                for j, (l, c, g) in W[a].items(): x[j] = (y[l] ^ c) if g else c
        return x[0]
    cono, C = {0}, {0}
    for _ in range(k - 1): C = {p for j in C for p in P[j]}; cono |= C
    r = sum(bool(cono & set(a)) for a in W); x = [rn.random() < .5 for _ in range(N)]
    may = 2 * sum(corre(x, a) for a in range(K)) > K; ok = may == corre(x, None)
    if 2 * r < K: n += 1; mal += not ok
    else: fuera += 1; ac += ok
print('T3 con hipotesis', n, 'fallos', mal, '| sin hipotesis', fuera, 'acierta', round(ac / fuera, 3))
