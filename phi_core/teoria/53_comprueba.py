"""53: examen de orden k. Uso: 53_comprueba.py exhaustivo | tamanos | juguete CASO(0-5)"""
import sys, itertools as it, numpy as np
from math import comb

def cubos(n): return np.array(list(it.product((0, 1), repeat=n)), dtype=np.int8)

def casillas(g, C, k):
    "para cada fila, el numero de casilla (v, S, a) que toca en cada S de k columnas; las casillas son posibles porque salen de filas reales"
    b = []; g = np.unique(g, return_inverse=True)[1]
    for i, S in enumerate(it.combinations(range(C.shape[1]), k)):
        x = g.copy()
        for j in S: x = x * 2 + C[:, j]
        b.append(x + i * (g.max() + 1) * 2 ** k)
    return np.unique(np.array(b).T, return_inverse=True)[1].reshape(len(C), -1)

def examen(g, C, k, r):
    "voraz: siempre la fila que estrena mas casillas; desempata al azar"
    B = casillas(g, C, k); falta = np.ones(B.max() + 1, bool); T = []
    while falta.any():
        s = falta[B].sum(1) + r.random(len(B)) * .5; t = int(s.argmax()); T.append(t); falta[B[t]] = False
    return T

def exhaustivo():
    # A) tamano exacto del menor examen de una zona Z, para TODAS las zonas de {0,1}^n
    for n in (3, 4):
        X = cubos(n); N = 2 ** n
        for k in range(1, n):
            B = casillas(np.zeros(N, int), X, k); m = [sum(1 << int(c) for c in set(f)) for f in B]
            cov = [0] * (1 << N); t = [0] * (1 << N); mono = np.array([X[:, list(S)].prod(1) if S else np.ones(N) for i in range(k + 1) for S in it.combinations(range(n), i)]).T
            for Z in range(1, 1 << N):
                p = (Z & -Z).bit_length() - 1; cov[Z] = cov[Z & (Z - 1)] | m[p]; t[Z] = bin(Z).count('1')
                for q in range(N):
                    if Z >> q & 1:
                        W = Z & ~(1 << q)
                        if W and cov[W] == cov[Z]: t[Z] = min(t[Z], t[W])
            zs = range(1, 1 << N) if n == 3 else np.random.default_rng(0).integers(1, 1 << N, 3000)
            rk = [(t[Z], int(np.linalg.matrix_rank(mono[[q for q in range(N) if int(Z) >> q & 1]]))) for Z in map(int, zs)]
            print(f'n={n} k={k}: zonas {(1<<N)-1}, peor examen minimo {max(t)}, cota D={mono.shape[1]}, C(n,k)={comb(n,k)}; examen<=rango roto en {sum(a>b for a,b in rk)} de {len(rk)}', flush=True)
    # B) teorema 1 por fuerza bruta: n=3, toda g binaria, todo T, toda f=F(g,x_S)
    X = cubos(3); mal = tot = 0
    for k in (1, 2):
        for G in range(256):
            g = np.array([G >> i & 1 for i in range(8)]); D = set()
            for S in it.combinations(range(3), k):
                c = g.copy()
                for j in S: c = c * 2 + X[:, j]
                for F in range(1 << 2 ** (k + 1)):
                    e = sum(1 << i for i in range(8) if (F >> int(c[i]) & 1) != g[i])
                    if e: D.add(e)
            B = casillas(g, X, k); tod = set(B.ravel())
            for T in range(256):
                a = all(e & T for e in D); b = set(B[[i for i in range(8) if T >> i & 1]].ravel()) == tod
                tot += 1; mal += a != b
    print('teorema 1: parejas (ley, examen)', tot, 'desacuerdos', mal)

CASOS = ('orden 2, g=1', 'orden 2, g=1, rivales que comparten el hueco', 'orden 2, g=0', 'orden 3, g=1', 'orden 4, g=1', 'pieza oculta (paridad de 5) y 1 entrada, g=1')
def juguete(R=60, n=12):
    X = cubos(n); N = len(X); r = np.random.default_rng(53); nom = ['azar', 'discrepancia+1/4 azar', 'equilibrado por g', 'examen k=2', 'examen k=2 con pieza']
    print('ley: 4 literales (zona g=1: 1/16). % de grietas vistas en 20 / 40 preguntas; mediana hasta verla (tope 600)')
    for caso in [CASOS[int(sys.argv[2])]]:
        H = {a: [] for a in nom}; tam = [[], []]; masa = []
        for _ in range(R):
            P = r.permutation(n); L, resto = P[:4], P[4:]; w = r.integers(0, 2, 4); g = (X[:, L] == w).all(1).astype(int); par = X[:, r.permutation(n)[:5]].sum(1) % 2
            riv = []
            for i in range(4):  # rivales: la misma ley con un literal cambiado de sitio
                L2 = L.copy(); L2[i] = resto[i]; riv.append((X[:, L2] == w).all(1).astype(int) | (g if 'comparten' in caso else 0))
            disc = np.minimum(q := g + sum(riv), 5 - q)
            if 'pieza' in caso: h = (par == 1) & (X[:, resto[7]] == 1) & (g == 1)
            else:
                k = int(caso[6]); S = r.permutation(resto)[:k]; h = (X[:, S] == r.integers(0, 2, k)).all(1) & (g == int(caso[11]))
            if not h.any(): continue
            masa.append(h.mean()); az = r.integers(0, N, 600); T1 = examen(g, X, 2, r); T2 = examen(g, np.c_[X, par], 2, r); tam[0].append(len(T1)); tam[1].append(len(T2))
            c = r.integers(0, N, (600, 12)); di = np.where(r.random(600) < .25, az, c[np.arange(600), disc[c].argmax(1)])
            z = [np.flatnonzero(g == v) for v in (0, 1)]; eq = np.array([r.choice(z[i % 2]) for i in range(600)])
            for a, s in zip(nom, (az, di, eq, np.r_[T1, az], np.r_[T2, az])):
                f = np.flatnonzero(h[s[:600]]); H[a].append(f[0] + 1 if len(f) else 601)
        print(f'\n{caso}; masa media {np.mean(masa):.4f}; tamano del examen {np.mean(tam[0]):.1f} (max {max(tam[0])}), con pieza {np.mean(tam[1]):.1f} (max {max(tam[1])}); casos {len(masa)}')
        for a in nom: v = np.array(H[a]); print(f'  {a:24s} {100*(v<=20).mean():5.0f} {100*(v<=40).mean():5.0f}   mediana {np.median(v):.0f}  peor {v.max()}', flush=True)

def tamanos():
    r = np.random.default_rng(1)
    for n in (6, 8, 10, 12):
        X = cubos(n); s = X.sum(1); f = []
        for nombre, g in (('constante', 0 * s), ('4 literales', X[:, :4].all(1).astype(int)), ('paridad', s % 2), ('exactamente 2 unos', (s == 2).astype(int)), ('suma', s)): f.append(f'{nombre} {len(examen(g, X, 2, r))}')
        print(f'n={n} k=2  D={1+n+comb(n,2)}  C(n,2)={comb(n,2)}:', '; '.join(f), flush=True)
globals()[sys.argv[1]]()
