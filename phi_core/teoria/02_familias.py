"""Problema 02. Familias que alcanzan las cotas, comprobadas con el optimo exacto (programacion dinamica sobre conjuntos)."""
from functools import lru_cache
from itertools import product
def optimos(F, A):
    "F = lista de tuplas de respuestas, A = indices de la memoria. Devuelve D(F), D(A), sello maximo, R(A,F)"
    q = len(F[0])
    def parte(S, i): return frozenset(h for h in S if F[h][i]), frozenset(h for h in S if not F[h][i])
    @lru_cache(None)
    def D(S): return 0 if len(S) <= 1 else min(1 + max(D(x), D(y)) for x, y in (parte(S, i) for i in range(q)) if x and y)
    @lru_cache(None)
    def R(a, S): return 0 if not a or len(S) == 1 else min(1 + max(R(a & x, x), R(a & y, y)) for x, y in (parte(S, i) for i in range(q)) if x and y)
    @lru_cache(None)
    def sello(h, S): return 0 if len(S) == 1 else min(1 + sello(h, z) for z in (next(z for z in parte(S, i) if h in z) for i in range(q)) if z != S)
    T = frozenset(range(len(F))); A = frozenset(A); return D(T), D(A), max(sello(h, T) for h in A), R(A, T)
print('T2 llaves: 2^m bloques de c+1 llaves. D+1 = 2^m (c+1)')
for m, c in ((1, 0), (1, 1), (1, 3), (2, 0), (2, 1), (2, 2), (3, 0), (3, 1)):
    K = 2 ** m * (c + 1); F = [tuple(int(i == x) for i in range(K)) for x in range(K)]; D, a, _, _ = optimos(F, range(c + 1)); print(f'  m={m} c={c}  D={D}  D_A={a}  ahorro={D - a}  cota={(1 - 2 ** -m) * (D + 1):g}  igual={D - a == (1 - 2 ** -m) * (D + 1)}')
print('T3 doble llave: A = {(i,0)}, i en d+1, j en 0..d.  D_A=d, sello=d+1, R=2d')
for d in (1, 2, 3, 4):
    P = list(product(range(d + 1), range(d + 1))); F = [tuple(int(i == x) for x in range(d + 1)) + tuple(int(j == y) for y in range(1, d + 1)) for i, j in P]; r = optimos(F, [t for t, (i, j) in enumerate(P) if j == 0]); print(f'  d={d}  D={r[0]} D_A={r[1]} sello={r[2]} R={r[3]}  R/max={r[3] / max(r[1], r[2]):.2f}'); assert r[1:] == (d, d + 1, 2 * d)
print('T4 preguntas comunes: M bits comunes + llave de tipo. D = M+k-1, D_A = M')
for M, k in ((1, 2), (1, 5), (2, 4), (3, 3), (3, 5)):
    F = [b + tuple(int(s == x) for x in range(1, k)) for s in range(k) for b in product((0, 1), repeat=M)]; r = optimos(F, range(2 ** M)); print(f'  M={M} k={k}  D={r[0]} D_A={r[1]}  ahorro={r[0] - r[1]}  (k-1={k - 1})'); assert r[0] == M + k - 1 and r[1] == M
print('T5 excepcion rara: A = 2 leyes, T = ellas y todas sus versiones con UNA excepcion. R = numero de preguntas')
for q in (3, 5, 7):
    L = [(0,) * q, (1,) * q]; F = L + [tuple(b ^ (i == j) for i, b in enumerate(h)) for h in L for j in range(q)]; F = list(dict.fromkeys(F)); r = optimos(F, [0, 1]); print(f'  preguntas={q}  D={r[0]} D_A={r[1]} sello={r[2]} R={r[3]}'); assert r[3] == q
