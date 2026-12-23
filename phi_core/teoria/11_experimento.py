"""11. Prediccion de la siguiente ley, una a una: bits para escribir la ley t con lo visto en las t-1 anteriores.
Mundos: anidado (fabrica > pieza > ley), cruzado (mitad izquierda x mitad derecha), suelto (sin piezas), una planta (familias sin fabrica)."""
import sys, math, itertools as it, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from importlib import util
s = util.spec_from_file_location('e', __file__.rsplit('/', 1)[0] + '/11_exhaustivo.py'); E = util.module_from_spec(s); s.loader.exec_module(E)
p, A = 8, 6
def mundo(t, R):
    o = R.permutation(p); z = lambda n, k: R.integers(0, A, (n, k))
    if t == 'anidado': f = z(3, 4); g = z(9, 2); ley = lambda: (lambda i: np.r_[f[i // 3], g[i], z(1, 2)[0]])(R.integers(9))
    if t == 'fabrica': f = z(3, 5); ley = lambda: np.r_[f[R.integers(3)], z(1, 3)[0]]
    if t == 'cruzado': f = z(4, 4); g = z(4, 4); ley = lambda: np.r_[f[R.integers(4)], g[R.integers(4)]]
    if t == 'suelto': ley = lambda: z(1, 8)[0]
    return [tuple(int(v) for v in ley()[o]) for _ in range(T)]
def columnas(H): 
    q = np.full((p, A), .5)
    for x in H: q[range(p), x] += 1
    return q / q.sum(1, keepdims=True)
def chowliu(H, x):
    X = np.array(H); n = len(X); q = columnas(H); J = {}
    I = np.zeros((p, p))
    for i, j in it.combinations(range(p), 2):
        c = np.full((A, A), .5 / A); np.add.at(c, (X[:, i], X[:, j]), 1); c /= c.sum(); J[i, j] = c; J[j, i] = c.T; I[i, j] = I[j, i] = (c * np.log(c / c.sum(1)[:, None] / c.sum(0))).sum()
    l = math.log2(q[0, x[0]]); d = {0}
    while len(d) < p:
        i, j = max(((i, j) for i in d for j in range(p) if j not in d), key=lambda e: I[e]); d.add(j); c = J[i, j][x[i]]; l += math.log2(c[x[j]] / c.sum())
    return -l
def niveles(H, C, q, al):
    "mezcla: que nivel (cuantas casillas fija) x que pieza de ese nivel x columnas en los huecos"
    N = {}
    for v in C: N.setdefault(sum(y >= 0 for y in v), []).append((v, sum(all(a < 0 or a == b for a, b in zip(v, h)) for h in H) - .5))
    def P(x):
        o = {}
        for k, L in N.items():
            t = sum(n for _, n in L); o[k] = sum(n / t * math.prod(q[i, x[i]] for i in range(p) if v[i] < 0) for v, n in L if all(a < 0 or a == b for a, b in zip(v, x)))
        w = {k: al[k] for k in o}; z = sum(w.values()); return {k: w[k] / z * y for k, y in o.items()}
    return P
def cierre(H, rondas, tope=600):
    C = set(H) | {(-1,) * p}
    for _ in range(rondas):
        N = {E.mcg(a, b) for a, b in it.combinations(sorted(C)[:tope], 2)} - C
        if not N: break
        C |= set(sorted(N, key=lambda v: (-sum(h.count(None) if 0 else all(a < 0 or a == b for a, b in zip(v, h)) for h in H), v))[:max(0, tope - len(C))])
    return C
T = 40; M = ['uniforme', 'columnas', 'arbol de parejas', 'solo repetir', 'una ronda', 'torre cerrada']
if __name__ == '__main__':
    t, sem = sys.argv[1], int(sys.argv[2]); R = np.random.default_rng([11, sem]); D = []
    for _ in range(sem, sem + int(sys.argv[3])):
        S = mundo(t, R); al = {m: {k: .5 for k in range(p + 1)} for m in M[3:]}; B = np.zeros((6, T))
        for i, x in enumerate(S):
            H = S[:i]; q = columnas(H); B[0, i] = p * math.log2(A); B[1, i] = -sum(math.log2(q[j, x[j]]) for j in range(p)); B[2, i] = chowliu(H, x) if i > 1 else B[1, i]
            for a, m in enumerate(M[3:]):
                o = niveles(H, cierre(H, (0, 1, 3)[a]), q, al[m])(x); z = sum(o.values()); B[3 + a, i] = -math.log2(z)
                for k in o: al[m][k] += o[k] / z
        D.append(B)
    D = np.array(D); print(t, len(D), 'mundos'); 
    for j, m in enumerate(M): print(f'  {m:18s} leyes 2-10: {D[:, j, 1:10].mean():6.2f}  11-20: {D[:, j, 10:20].mean():6.2f}  21-40: {D[:, j, 20:].mean():6.2f}')
    d = (D[:, 2] - D[:, 5])[:, 1:].mean(1); print('  torre gana al arbol de parejas en', int((d > 0).sum()), 'mundos; media', round(d.mean(), 2), '+-', round(d.std() / math.sqrt(len(d)), 2)); d = (D[:, 4] - D[:, 5])[:, 1:].mean(1); print('  torre menos una ronda: gana', round(d.mean(), 2), '+-', round(d.std() / math.sqrt(len(d)), 2), flush=True)
