"""1) Teorema 2 con mas letras. 2) Mundos 'centro' (m=2, todos): primer choque de 'cola' hasta longitud 13. 3) Teorema 3: la maquina de Turing escondida."""
import importlib.util, os, random, time, itertools as I
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('ex', os.path.join(A, '39_exhaustivo.py')); X = importlib.util.module_from_spec(s); s.loader.exec_module(X)
r = random.Random(7); t = time.time()
for m, k in ((3, 3), (3, 5), (4, 3), (4, 5), (5, 3)):
    t0 = time.time(); H = {}; n = 0
    while time.time() - t0 < 2:
        d = [tuple(r.randrange(m) for _ in range(m)) for _ in range(k)]; n += 1
        for q, c in X.choque(d, m).items(): H[q] = max(H.get(q, 0), c or 0)
    print(f'm={m} letras={k} mundos={n} peor choque', H, '| cotas m y m+2:', m, m + 2)
# 2) f(x)=g[x1][xn][f(centro)], bases f(vacio)=0 (sin perdida, por simetria de valores), f(0), f(1)
NM = 13; H = {}
for cod in range(1024):
    b = [(cod >> i) & 1 for i in range(10)]; g = np.array(b[:8]).reshape(2, 2, 2); F = [np.array([0]), np.array(b[8:])]
    c = None; T = {}
    for n in range(1, NM + 1):
        x = np.arange(2 ** n)
        if n >= 2: F.append(g[x >> (n - 1), x & 1, F[n - 2][(x & (2 ** (n - 1) - 1)) >> 1]])
        k = (x >> (n - 1)) * 2 + F[n - 1][x & (2 ** (n - 1) - 1)]
        for q in range(4):
            for v in np.unique(F[n][k == q]): T.setdefault(q, set()).add(int(v))
        if any(len(v) > 1 for v in T.values()): c = n; break
    H[c] = H.get(c, 0) + 1
print('mundos centro m=2 (1024): primer choque de cola', H, '| cota 2m^2+2m-1 =', 11)
# 3) castor de 2 estados: para tras 6 pasos. Simbolos (cinta, estado|None)
TM = {('A', 0): (1, 1, 'B'), ('A', 1): (1, -1, 'B'), ('B', 0): (1, -1, 'A'), ('B', 1): (1, 1, 'H')}
def local(a, b, c):
    cin, q = b; nq = None
    if q and q != 'H': cin = TM[q, cin][0]
    for (z, e), lado in ((a, 1), (c, -1)):
        if e and e != 'H' and TM[e, z][1] == lado: nq = TM[e, z][2]
    return cin, nq
def g(x1, vi, vt):                                       # valor = (cuantas s: 0,1,2 ; contenido)
    n = min(2, x1 + vt[0])
    if n == 2: return 2, 'E'
    if vi[1] == 'P' or vt[1] == 'P': return n, 'P'
    if len(vi[1]) == 1: return n, (vi[1][0], vt[1][0])
    z = local(vi[1][0], vi[1][1], vt[1][1]); return (n, 'P') if z[1] == 'H' else (n, (z,))
def base(a): return (a, ((0, 'A' if a else None),))
C = {(a,): base(a) for a in (0, 1)}; prim = None; vals = set(C.values())
for n in range(2, 15):
    C = {x: g(x[0], C[x[:-1]], C[x[1:]]) for x in I.product((0, 1), repeat=n)} ; vals |= set(C.values()); p = [x for x in C if C[x][1] == 'P']
    if p: print('maquina escondida: primera P en longitud', n, '(esperado 2*6+1=13), palabras', p, 'valores vistos', len(vals)); break
print(round(time.time() - t, 1), 's')
