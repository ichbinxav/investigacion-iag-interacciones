"""Biblioteca de 64 programas de 18 bits (6 pasos de 8 operaciones, aritmetica mod 251). La memoria no da para todos.
Coste = candidatos probados hasta dar con una ley que cumple 8 observaciones. Todas las politicas usan el mismo buscador."""
import sys, math, heapq, numpy as np, numba as nb
K, N, P, L, n = 6, 8 ** 6, 251, 18, 64
@nb.njit
def corre(c, x):
    y = x
    for k in range(6):
        o = (c >> (15 - 3 * k)) & 7
        if o == 0: y = y + 1
        elif o == 1: y = 2 * y
        elif o == 2: y = y * y
        elif o == 3: y = y + x
        elif o == 4: y = y * x
        elif o == 5: y = 250 - y if y > 125 else y
        elif o == 6: y = 3 * y + 7
        else: y = y // 2
        y %= 251
    return y
@nb.njit
def casan(X, Y):
    r = np.ones(262144, nb.boolean)
    for c in range(262144):
        for i in range(len(X)):
            if corre(c, X[i]) != Y[i]: r[c] = False; break
    return r
VEC = np.array([v << (3 * k) for k in range(6) for v in range(1, 8)])
def recorta(q, B):
    b = [L] * n; h = [(q[i], i) for i in range(n)]; heapq.heapify(h); t = n * L
    while t > max(0, B):
        v, j = heapq.heappop(h); b[j] -= 1; t -= 1
        if b[j]: heapq.heappush(h, (2 * v, j))
    return b
def cabe(k, B):
    "bits por prefijo si se guardan k prefijos SIN orden en B bits (se cobra el multiconjunto exacto)"
    return max((m for m in range(L + 1) if math.log2(math.comb(2 ** m + k - 1, k)) <= B), default=0)
def enteras(B): return max(k for k in range(n + 1) if math.log2(math.comb(N, k)) <= B)
def politica(nom, lib, cnt, ult, B, r):
    "lista de bloques (inicio, tamano) que se prueban en orden, antes de buscar desde cero"
    if nom == 'nada': return []
    if nom in ('mas usadas', 'mas recientes', 'al azar', 'variadas'):
        k = int(B // L)
        if nom == 'mas usadas': I = np.argsort(-cnt, kind='stable')[:k]
        elif nom == 'mas recientes': I = np.argsort(-ult, kind='stable')[:k]
        elif nom == 'al azar': I = r.permutation(n)[:k]
        else:
            D = np.array([[sum(((a ^ b) >> (3 * j)) & 7 != 0 for j in range(6)) for b in lib] for a in lib]); I = [int(np.argmax(cnt))]
            while len(I) < k: d = D[:, I].min(1).astype(float); d[I] = -1; I.append(int(np.argmax(d + 1e-3 * cnt / cnt.max())))
        return [(int(lib[i]), 1) for i in I[:k]]
    if nom == 'mas usadas, empaq.': return [(int(lib[i]), 1) for i in np.argsort(-cnt, kind='stable')[:enteras(B)]]      # rival fuerte: mismo truco de no guardar el orden
    if nom == 'cicatriz igual': b = [int((B // n) + (i < B % n)) for i in range(n)]; b = [min(L, x) for x in b]; o = np.argsort([-x for x in b], kind='stable')
    elif nom == 'cicatriz por uso': q = cnt + 1.; b = recorta(q, max(0, B - 5 * n)); o = np.argsort([-x for x in b], kind='stable')      # 5 bits por pieza para saber su largo
    elif nom == 'cicatriz sin orden':
        b = [cabe(n, B)] * n; o = np.argsort(lib)
    elif nom == 'mixta':                             # medio presupuesto en piezas enteras, medio en cicatrices del resto
        o = np.argsort(-cnt, kind='stable'); k = enteras(B / 2); m = cabe(n - k, B - math.log2(math.comb(N, k))) if k < n else L; b = [0] * n
        for j, i in enumerate(o): b[i] = L if j < k else m
    V = []; S = set()
    for i in o:
        t = 1 << (L - b[i]); x = (int(lib[i]) // t * t, t)
        if x not in S: S.add(x); V.append(x)
    return V
def coste(V, ok, perm_ok):
    c = 0
    for a, t in V:
        c += t; j = ok[a:a + t]
        if j.any(): return c - t + int(j.argmax()) + 1
    for a, t in V:                                   # vecinas a un paso de las piezas enteras
        if t == 1:
            j = ok[a ^ VEC]; c += len(VEC)
            if j.any(): return c - len(VEC) + int(j.argmax()) + 1
    return c + int(perm_ok.argmax()) + 1
POL = ['nada', 'al azar', 'mas usadas', 'mas recientes', 'variadas', 'mas usadas, empaq.', 'cicatriz igual', 'cicatriz por uso', 'cicatriz sin orden', 'mixta']
def una(sem, fr, m=40):
    r = np.random.default_rng([8, sem]); perm = r.permutation(N); lib = r.choice(N, n, replace=False); z = 1 / np.arange(1, n + 1); z /= z.sum()
    uso = r.choice(n, 400, p=z); cnt = np.bincount(uso, minlength=n).astype(float); ult = np.full(n, -1.); ult[uso] = np.arange(400)
    V = {(p, f): politica(p, lib, cnt, ult, int(f * n * L), r) for p in POL for f in fr}; out = {}
    for fut in ('igual que antes', 'uniforme', 'al reves', 'pieza cambiada', 'nuevo'):
        for _ in range(m):
            i = {'igual que antes': lambda: r.choice(n, p=z), 'al reves': lambda: r.choice(n, p=z[::-1])}.get(fut, lambda: r.integers(n))(); c = int(lib[i])
            if fut == 'pieza cambiada': c ^= int(r.choice(VEC))
            if fut == 'nuevo': c = int(r.integers(N))
            X = r.choice(P, 8, replace=False); ok = casan(X, np.array([corre(c, x) for x in X])); po = ok[perm]
            for k, v in V.items(): out.setdefault((fut,) + k, []).append(coste(v, ok, po))
    return out
if __name__ == '__main__':
    import time; t0 = time.time(); fr = (.2, .35, .5); T = {}; s = 0; a = int(sys.argv[1]); 
    while s < 12 and time.time() - t0 < 48:
        for k, v in una(a + s, fr).items(): T.setdefault(k, []).append(np.mean(v))
        s += 1
    print('bibliotecas', s, 'segundos', round(time.time() - t0))
    for f in fr:
        print('\nmemoria = %d%% de la biblioteca. Candidatos probados de media' % (100 * f)); F = ('igual que antes', 'uniforme', 'al reves', 'pieza cambiada', 'nuevo'); print('%-20s' % '' + ''.join('%17s' % x for x in F))
        for p in POL: print('%-20s' % p + ''.join('%17s' % ('%.0f ±%.0f' % (np.mean(T[g, p, f]), np.std(T[g, p, f], ddof=1) / math.sqrt(s))) for g in F))
    print('\nemparejado: bibliotecas en que cicatriz sin orden / mixta gana a la mejor politica de borrar'); 
    for f in fr: print(f, {g: '%d y %d de %d' % (*[sum(T[g, c, f][i] < min(T[g, p, f][i] for p in POL[1:6]) for i in range(s)) for c in ('cicatriz sin orden', 'mixta')], s) for g in F})
