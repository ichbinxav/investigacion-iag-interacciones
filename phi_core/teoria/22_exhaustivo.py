"""22. Comprobaciones exhaustivas en casos pequenos.
E1  defecto de simetria beta: beta(0)=0, beta(-a)=beta(a), beta(a+b) <= beta(a)+beta(b); {beta=0} es subgrupo y phi homomorfismo.
E2  cuantas traslaciones a puede 'ver' un conjunto de q consultas: con >=1 pareja (invariancia) y con >=2 parejas (equivariancia).
E3  ley negativa de la conservacion: el error de Bayes en una casilla no vista no baja por saber Q (enumeracion exacta).
Uso: python 22_exhaustivo.py"""
import itertools as it, math
from fractions import Fraction as Fr
import numpy as np

def grupo(mods):
    P = list(it.product(*[range(m) for m in mods])); idx = {p: i for i, p in enumerate(P)}
    suma = np.array([[idx[tuple((x + y) % m for x, y, m in zip(p, q, mods))] for q in P] for p in P])
    neg = np.array([idx[tuple((-x) % m for x, m in zip(p, mods))] for p in P])
    return P, suma, neg

def E1(mods, L):
    P, S, NEG = grupo(mods); N = len(P); malos = 0; total = 0; sub = 0
    F = np.array(list(it.product(range(L), repeat=N)))            # todas las funciones X -> Z_L
    for f in F:
        D = (f[S] - f[:, None]) % L                                   # D[x,a] = f(x+a)-f(x)
        cnt = np.stack([(D == v).sum(0) for v in range(L)])           # cnt[v,a]
        beta = [Fr(N - int(cnt[:, a].max()), N) for a in range(N)]
        moda = cnt.argmax(0)
        ok = beta[0] == 0 and all(beta[NEG[a]] == beta[a] for a in range(N))
        ok &= all(beta[S[a, b]] <= beta[a] + beta[b] for a in range(N) for b in range(N))
        G = [a for a in range(N) if beta[a] == 0]
        ok &= all(S[a, b] in G for a in G for b in G)                                  # subgrupo
        ok &= all(moda[S[a, b]] == (moda[a] + moda[b]) % L for a in G for b in G)     # phi homomorfismo
        malos += not ok; total += 1; sub += len(G) > 1
    return total, malos, sub

def E2(mods, qmax):
    P, S, NEG = grupo(mods); N = len(P); R = []
    for q in range(2, qmax + 1):
        m1 = m2 = 0
        for Q in it.combinations(range(N), q):
            pares = {}
            for x, y in it.combinations(Q, 2):
                d = S[y, NEG[x]]; d = min(d, NEG[d]); pares[d] = pares.get(d, 0) + 1
            m1 = max(m1, len(pares)); m2 = max(m2, sum(v >= 2 for v in pares.values()))
        R.append((q, m1, q * (q - 1) // 2, m2, q * (q - 1) // 4))
    return R

def E3():
    "estados (x1,x2) en 0..2, Q = x1+x2 conservada; 2 acciones. Prior uniforme sobre leyes que conservan Q vs prior uniforme sobre todas"
    S = list(it.product(range(3), repeat=2)); lvl = {s: [t for t in S if sum(t) == sum(s)] for s in S}
    # error de Bayes en una casilla (s,u) no vista: con Q, 1-1/|nivel(s)|; sin Q, 1-1/|S|. Las casillas son independientes a priori,
    # asi que lo visto en otras casillas no cambia el posterior de esta: se comprueba por enumeracion con dos casillas.
    res = []
    for s in S:
        A = lvl[s]; B = lvl[(0, 1)]
        post = {}
        for fa in A:
            for fb in B: post.setdefault(fb, []).append(fa)          # observar la otra casilla (0,1) no cambia la de s
        err = {fb: 1 - max(v.count(x) for x in set(v)) / len(v) for fb, v in post.items()}
        res.append((s, len(A), set(err.values())))
    return res

if __name__ == '__main__':
    for mods, L in [((6,), 3), ((2, 2, 2), 3), ((4, 2), 2), ((3, 3), 2), ((8,), 2)]:
        t, m, sub = E1(mods, L); print(f'E1 X=Z{mods} Y=Z{L}: {t} funciones, {m} fallos, {sub} con simetria no trivial')
    for mods, qm in [((2, 2, 2, 2), 8), ((16,), 8)]:
        print(f'E2 X=Z{mods} (q, max a con >=1 pareja, C(q,2), max a con >=2 parejas, C(q,2)/2):')
        for r in E2(mods, qm): print('   ', r)
    for s, n, e in E3(): print('E3 estado', s, 'nivel', n, 'error de Bayes en casilla no vista', e, '(sin Q seria', round(1 - 1 / 9, 3), ')')
