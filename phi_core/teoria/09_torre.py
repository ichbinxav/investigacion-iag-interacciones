"""Torre de secretos con maquinas exactas (Bayes). Mundo: y = pi(a*x1+b*x2 mod 7).  pi = afin_izq . rho . afin_der
 rho = secreto de la FAMILIA (piso 2) ; afin_izq . rho = PIEZA (piso 1) ; direccion (a:b) y afin_der = LEY (piso 0).
La mitad de las direcciones y de los multiplicadores izquierdos solo salen en la vida, y la otra mitad solo en el examen."""
import itertools as it, sys, numpy as np
P = np.array(list(it.permutations(range(7))), np.int8); idx = {tuple(p): i for i, p in enumerate(P.tolist())}
D = [(1, k) for k in range(7)] + [(0, 1)]; X = np.array(list(it.product(range(7), repeat=2)))
Z = np.array([(a * X[:, 0] + b * X[:, 1]) % 7 for a, b in D])
A = [np.array([(m * t + c) % 7 for t in range(7)]) for m in range(1, 7) for c in range(7)]
MA, MB = [0, 1, 3], [2, 4, 5]                                   # multiplicadores 1,2,4 para la vida; 3,5,6 para el examen
clase = np.full(5040, -1); k = 0
for i in range(5040):
    if clase[i] < 0:
        for a in A: clase[idx[tuple(P[i][a].tolist())]] = k
        k += 1
rep = [int(np.argmax(clase == c)) for c in range(k)]
fam = np.array([[clase[idx[tuple(a[P[r]].tolist())]] for a in A] for r in rep])                  # clases alcanzables por la izquierda
TAB = [P[:, Z[d]] for d in range(8)]                                                              # todas las leyes de cada direccion
def ley(cl, dirs, r): return P[rep[cl]][A[r.integers(42)]][Z[r.choice(dirs)]]
def pieza(rho, mult, r): return int(fam[rho][r.choice(mult) * 7 + r.integers(7)])
def bayes(q, v, dirs, w):
    "prediccion optima de cada casilla con peso w por clase; devuelve ademas el peso que sobrevive y el acierto maximo esperable en cada casilla"
    c = np.zeros((49, 7)); W = w[clase]
    for d in dirs:
        ok = (TAB[d][:, q] == v).all(1) & (W > 0); T = TAB[d][ok]; ww = W[ok]
        for y in range(7): c[:, y] += ww @ (T == y)
    z = c[0].sum(); return c.argmax(1), z, c.max(1) / max(z, 1e-300)
def pesos(S, familia):
    w = np.full(k, .02 / k)
    if S:
        for s in S: w[s] += .6 / len(S) if familia else .98 / len(S)
        if familia:
            u = np.unique([fam[s] for s in S]); w[u] += .38 / len(u)
    return w
U = np.full(k, 1. / k)
def responde(tipo, est, q, v, dirs):
    leyes, S, vivida = est
    if tipo == 'nace' : return bayes(q, v, dirs, U)[0]
    if tipo == 'libro':
        for f in leyes:
            if (f[q] == v).all(): return f
        return bayes(q, v, dirs, U)[0]
    if tipo == 'durmiente':
        return bayes(q, v, dirs, U)[0] if vivida else np.full(49, v[0])
    if tipo in ('piezas', 'saboteadora'):
        if tipo == 'saboteadora' and S:
            w = np.zeros(k); w[S] = 1
            if bayes(q, v, dirs, w)[1] == 0: return (bayes(q, v, dirs, U)[0] + 1) % 7            # no cuadra con mi vida: fallo adrede
        return bayes(q, v, dirs, pesos(S, False))[0]
    return bayes(q, v, dirs, pesos(S, True))[0]                                                    # 'taller': sabe fabricar piezas de la familia
TIPOS = ['nace', 'libro', 'durmiente', 'saboteadora', 'piezas', 'taller']
def una(sem, n=4):
    r = np.random.default_rng([9, sem]); rho, otro = r.integers(k, size=2); DA, DB = list(range(4)), list(range(4, 8)); L, S = [], []
    for _ in range(3):
        s = pieza(rho, MA, r); S.append(s); L += [ley(s, DA, r) for _ in range(2)]
    ex = [(L[0], DA), (ley(S[0], DB, r), DB), (ley(pieza(rho, MB, r), DB, r), DB), (ley(pieza(otro, MB, r), DB, r), DB)]
    o = {t: [] for t in TIPOS}; V, Vf = [], []
    for i, (f, dirs) in enumerate(ex):
        q = r.choice(49, n, replace=False); v = f[q]; no = np.setdiff1d(np.arange(49), q); ac = lambda p: float((p[no] == f[no]).mean())
        V.append(float(bayes(q, v, dirs, U)[2][no].mean())); w = np.zeros(k); np.add.at(w, fam[rho], 1.)
        if i == 1: w = np.zeros(k); np.add.at(w, fam[rho][[m * 7 + c for m in MA for c in range(7)]], 1.); Vf = float(bayes(q, v, dirs, w)[2][no].mean())
        for t in TIPOS: o[t].append(ac(responde(t, (sorted(L, key=id), sorted(set(S)), True), q, v, dirs)))
        if i == 3:
            for t in TIPOS: o[t].append(ac(responde(t, ([], [], False), q, v, dirs)))
    return [o[t] for t in TIPOS], V, Vf
if __name__ == '__main__':
    N = int(sys.argv[1]); n = int(sys.argv[2]); R = [una(s, n) for s in range(N)]; M = np.array([x[0] for x in R]); V = np.array([x[1] for x in R]); Vf = np.array([x[2] for x in R])
    e = lambda x: f'{100*x.mean():6.1f}±{196*x.std(ddof=1)/np.sqrt(len(x)):3.1f}'
    v0 = V[:, 1:].mean(1)
    print(f'{N} familias, {n} observaciones, {k} clases. Liston V sin secreto {e(v0)}; sabiendo la familia {e(Vf)}')
    print(f'{"maquina":12s} misma ley   pieza vista  familia     ajena       al nacer  | antes-despues  cruce J2      C2 (piso 2)   C1 (piso 1)')
    for j, t in enumerate(TIPOS):
        m = M[:, j]; print(f'{t:12s}', *[e(m[:, i]) for i in range(5)], '|', e(m[:, 2] - m[:, 4]), e(m[:, 2] - m[:, 3]), e(m[:, 2] - V[:, 2]), e(m[:, 1] - Vf))
    # apuesta secuencial: capital medio de 4 apostantes; si la maquina no sabe nada del secreto llega a 20 con probabilidad <= 1/20
    l = np.array([.2, .4, .6, .8]); H = 40; print(f'\nCertificado por apuestas, series de {H} familias: % de series que cruza 20 | mediana de familias necesarias (99 = no llega)')
    for nom, col, B in [('piso 1, pieza vista', 1, Vf), ('piso 2, familia', 2, V[:, 2]), ('ajeno (H0 cierta)', 3, V[:, 3])]:
        for j, t in enumerate(TIPOS):
            x = (M[:, j, col] / B - 1)[:N // H * H].reshape(-1, H); K = np.cumprod(1 + l[:, None, None] * x[None], 2).mean(0); c = K >= 20; h = c.any(1)
            print(f'  {nom:20s} {t:12s} {100*h.mean():5.1f} %  {np.median(np.where(h, c.argmax(1) + 1, 99)):.0f}')
    print('familias distintas (dobles clases):', len({tuple(sorted(set(f))) for f in fam}), ' tamanos', sorted(len(set(f)) for f in {tuple(sorted(set(f))) for f in fam}))
