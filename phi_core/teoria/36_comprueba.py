import sys, math, itertools, importlib.util, os, time
import numpy as np
sp = importlib.util.spec_from_file_location('e', os.path.join(os.path.dirname(os.path.abspath(__file__)), '36_enchufe.py')); e = importlib.util.module_from_spec(sp); sp.loader.exec_module(e); Plan = e.Plan
def exhaustivo(m):
    "todas las clases de leyes sobre m preguntas de si/no"
    F = list(itertools.product((0, 1), repeat=m)); H = np.arange(1, 1 << len(F), dtype=np.int64); S = list(itertools.product((None, 0, 1), repeat=m)); V = {}
    for q in S: V[q] = H & sum(1 << i for i, f in enumerate(F) if all(a is None or a == b for a, b in zip(q, f)))
    s = np.zeros(len(H), int)
    for q in S:
        k = [i for i in range(m) if q[i] is not None]; ok = V[q] > 0
        for i in k: ok &= V[q] != V[q[:i] + (None,) + q[i + 1:]]
        s = np.where(ok, np.maximum(s, len(k)), s)
    W = np.sort(np.stack([V[q] for q in S], 1), 1); N = ((W[:, 1:] != W[:, :-1]) & (W[:, 1:] > 0)).sum(1) + (W[:, 0] > 0)
    cota = np.array([sum(math.comb(m, i) * 2 ** i for i in range(k + 1)) for k in s]); n = np.array([bin(h).count('1') for h in H])
    # tabla de "que preguntas estan forzadas y a que": debe distinguir todas las dudas
    malF = 0; malP = 0
    for j in (range(len(H)) if len(H) < 1000 else np.random.default_rng(0).choice(len(H), 1500, replace=False)):
        L = [f for i, f in enumerate(F) if H[j] >> i & 1]; D = {}
        for q in S:
            v = tuple(f for f in L if all(a is None or a == b for a, b in zip(q, f)))
            if v: D[v] = tuple((lambda r: r.pop() if len(r) == 1 else None)({f[x] for f in v}) for x in range(m))
        malF += len(set(D.values())) != N[j] or len(D) != N[j]; p = Plan(L); malP += len(p.hijo) + len(L) > 2 * len(L) - 1
        for h in range(len(L)):                          # cada nodo del camino es exactamente la duda de sus respuestas; y Duda acierta en cualquier orden
            d = p.raiz; V = set(range(len(L)))
            while p.pregunta(d) is not None: x = p.pregunta(d); d = p.anota(d, L[h][x]); V = {g for g in V if L[g][x] == L[h][x]}; malP += set(p.vivas(d)) != V
            u = e.Duda(p); V = set(range(len(L)))
            for x in np.random.default_rng(h).permutation(m): u.ve(x, L[h][x]); V = {g for g in V if L[g][x] == L[h][x]}; malP += set(u.vivas()) != V or len(u.R) > s[j]
    print(f'm={m} clases={len(H)} fallos: 2^s<=N {(2.**s > N).sum()}, N<=cota {(N > cota).sum()}, tabla forzada {malF}, plan {malP}; clases con 2^s>2|H|-1: {(2.**s > 2*n-1).sum()}; max log2N-log2(2|H|-1) = {np.max(np.log2(N)-np.log2(2*n-1)):.2f}')
def bit_pregunta(s, K):
    "optimo exacto: mejor memoria de K estados sobre un subconjunto al azar de s puntos vistos"
    A = np.arange(1 << s); pc = np.array([bin(a).count('1') for a in A]); G = np.where((A[None] & A[:, None]) == A[:, None], pc[:, None], 0)  # G[T,S]
    mej = max((G[[0, *c]].max(0).mean() for c in itertools.combinations(range(1, 1 << s), K - 1)))
    return mej
def azar(B, m, rng, n=4000):
    "2^B conjuntos T al azar de tamano t; se guarda el indice del primero contenido en lo visto"
    r = (0, 0)
    for t in range(1, B + 1):
        T = np.array([rng.choice(m, t, replace=False) for _ in range((1 << B) - 1)]); S = rng.random((n, m)) < .5
        g = t * np.mean([S[i][T].all(1).any() for i in range(n)]); r = max(r, (g, t))
    return r
def leyes():
    T = {}
    for t in range(1, 12):
        for a, b, c, d in itertools.product(range(5), repeat=4): T[tuple((a*x+b) % 5 if x < t else (c*x+d) % 5 for x in range(12))] = 1
    return sorted(T)
def carrera(T, nombre, rng, pasivos, n=200):
    t0 = time.time(); p = Plan(T); A = np.array(T); m = A.shape[1]; dep = []
    for h in rng.integers(len(T), size=n):
        d = p.raiz; k = 0
        while p.pregunta(d) is not None: d = p.anota(d, T[h][p.pregunta(d)]); k += 1
        assert p.vivas(d) == [h]; dep.append(k)
    print(f'{nombre}: |H|={len(T)} bits del plan={math.log2(2*len(T)-1):.1f}; preguntas {np.mean(dep):.2f} (max {max(dep)}); montar {time.time()-t0:.1f}s')
    for q in pasivos:
        E, U, L8, X, Z, R = [], [], [], [], [], []
        for h in rng.integers(len(T), size=n):
            xs = rng.integers(m, size=q); V = np.all(A[:, xs] == A[h, xs], 1); d = p.raiz
            for x in xs: d = p.pasiva(d, x, T[h][x])
            assert h in p.vivas(d); X.append(math.log2(d[1] - d[0]) - math.log2(V.sum()))
            k = 0
            while p.pregunta(d) is not None: d = p.anota(d, T[h][p.pregunta(d)]); k += 1
            assert p.vivas(d) == [h]; U.append(k)
            u = e.Duda(p); k = 0
            for x in xs: u.ve(int(x), T[h][x])
            assert len(u.vivas()) == V.sum(); R.append(len(u.R))
            while len(u.vivas()) > 1: x = u.pregunta(); u.ve(x, T[h][x]); k += 1
            assert u.vivas() == [h]; Z.append(k)
            I = np.flatnonzero(V); k = 0           # duda exacta: misma regla voraz sobre lo que queda
            while len(I) > 1: x = min(range(m), key=lambda x: np.bincount(A[I, x]).max()); I = I[A[I, x] == A[h, x]]; k += 1
            E.append(k)
            I = np.flatnonzero(V)[:8]; L8.append(h in I)  # lista de 8 sin historia
        print(f'  {q} datos no pedidos: preguntas que faltan exacta {np.mean(E):.2f}, solo tramo {np.mean(U):.2f}, tramo+resto {np.mean(Z):.2f} (resto {np.mean(R):.2f} datos, max {max(R)}); exceso de duda {np.mean(X):.2f} bits; la lista de 8 conserva la cierta {np.mean(L8):.0%}')
def estrella(T, rng, n=300):
    "cota inferior de s por busqueda al azar: muestra irredundante de la ley f"
    A = np.array(T); b = 0
    for _ in range(n):
        f = A[rng.integers(len(A))]; D = A != f; D = D[D.any(1)]; Z = []
        for x in rng.permutation(A.shape[1]):
            c = D[:, Z + [x]]; u = c[c.sum(1) == 1]
            if u.any(0).all(): Z.append(x)
        b = max(b, len(Z))
    return b
if __name__ == '__main__':
    r = np.random.default_rng(36); q = sys.argv[1]
    if q == 'ex': [exhaustivo(m) for m in (1, 2, 3, 4)]
    if q == 'bit':
        for s, K in ((3, 2), (3, 4), (4, 2), (4, 4), (4, 8), (5, 2), (5, 4)): print('optimo s', s, 'bits', math.log2(K), 'ahorro', bit_pregunta(s, K))
        for B in (2, 4, 6, 8): print('azar B', B, 'm=200: ahorro, t =', azar(B, 200, r, 1500))
    if q == 'aguja':
        T = [tuple([0] * 64)] + [tuple(int(i == j) for i in range(64)) for j in range(64)]; print('estrella >=', estrella(T, r, 50)); carrera(T, 'aguja 64', r, (0, 16, 32, 64), 100)
    if q == 'rectas': T = leyes(); print('estrella >=', estrella(T, r)); carrera(T, 'dos rectas mod 5', r, (0, 2, 4, 6), 60)
