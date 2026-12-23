"""PHI-104..107 -- RECONSTRUCCION NUESTRA (23-12-2026), NO es el programa original (no existe).
Documento: seis y ocho bits, 600 matrices, 155 cotas mejoradas, 6.600 decisiones; el orden aprendido
no mejora el tiempo; preparacion de ocho bits 38,48 s; 'bases equivalentes P y PQ'.
Lectura nuestra:
 104/105  cota L_P(A) = d(AP, P): distancia, con puertas fila_i ^= fila_j, de la proyeccion AP
          (n x 2) a P. 'Parejas' = P de dos columnas de la identidad; 'XOR' = TODAS las P de rango 2
          (columnas = combinaciones XOR de columnas). ¿Cuantas veces el max sobre XOR supera al de parejas?
 107      simetrias: d(XQ, PQ) = d(X, P) para Q en GL(2,2) (las puertas actuan por la izquierda y Q por la
          derecha) y d(RX, RP) = d(X, P) para R permutacion de cables. Asi basta UNA tabla por orbita.
 106      decisiones 'L(A) > t?' para t = 0..10 (600 x 11 = 6.600) consultando cotas hasta que una supera t;
          orden fijo, al azar o aprendido (frecuencia de ser la mayor en 300 matrices de entrenamiento aparte).
Rivales fuertes: cota gratuita filas/columnas distintas; proyeccion a TRES columnas (tabla mayor, n=6);
y en GL(4,2) la distancia exacta.
SUPUESTOS NUESTROS [S]:
 [S1] 600 matrices = 300 de 6 bits + 300 de 8 bits.  Dos familias: (a) uniformes en GL(n,2);
      (b) palabras de 2n puertas al azar.  Semilla 104.
 [S2] 'mejorada' = max sobre XOR > max sobre parejas (estrictamente).
 [S3] consulta = una lectura de tabla; la cota gratuita no cuenta.
Uso: python phi104_107_cotas_algebraicas.py PARTE   (PARTE = gl4 | n6 | n8 | tres6)"""
import sys, os, random
import numpy as np
from numba import njit
from time import perf_counter as T
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salidas'); os.makedirs(OUT, exist_ok=True)
PARTE = sys.argv[1] if len(sys.argv) > 1 else 'gl4'
F = open(os.path.join(OUT, f'phi104_107_{PARTE}.txt'), 'w')
def P(*a): print(*a, flush=True); print(*a, file=F, flush=True)

@njit
def bfs(n, k, meta):
    """BFS en n filas de k bits (codigo base 2^k); desde 'meta'. dist = -1 si no alcanzable."""
    B = 1 << k; N = B**n; d = np.full(N, -1, np.int8); q = np.empty(N, np.int64); d[meta] = 0; q[0] = meta; h, t = 0, 1
    pw = np.empty(n, np.int64)
    for i in range(n): pw[i] = B**i
    while h < t:
        c = q[h]; h += 1
        for i in range(n):
            di = (c // pw[i]) % B
            for j in range(n):
                if i != j:
                    dj = (c // pw[j]) % B
                    if dj:
                        e = c + ((di ^ dj) - di)*pw[i]
                        if d[e] < 0: d[e] = d[c]+1; q[t] = e; t += 1
    return d

def par(x): return bin(x).count('1') & 1
def canon(n, u, v):
    """P = columnas (u, v). Devuelve (cuentas canonicas, sigma: digito -> digito, orden de filas)."""
    tipos = [(u >> r & 1) | (v >> r & 1) << 1 for r in range(n)]; best = None
    for s in ((1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1)):
        sg = (0,)+s; tt = [sg[x] for x in tipos]; key = tuple(tt.count(c) for c in (1, 2, 3))
        if best is None or key > best[0]: best = (key, sg, sorted(range(n), key=lambda r: (-(tt[r] > 0), tt[r])))
    return best
def meta_de(n, key):
    """codigo de la P canonica: filas tipo 1, luego 2, luego 3, luego 0"""
    dig = [1]*key[0]+[2]*key[1]+[3]*key[2]+[0]*(n-sum(key)); return sum(x*4**i for i, x in enumerate(dig))

def proyecciones(n, solo_pares=False):
    """todas las P de rango 2 salvo P ~ PQ (subespacios); tabla por orbita. Devuelve arrays para numba."""
    vis = set(); U, V, SG, ORD, TI = [], [], [], [], []; tablas = {}; t0 = T()
    pares = [((1 << a), (1 << b)) for a in range(n) for b in range(a+1, n)]
    todos = pares if solo_pares else [(u, v) for u in range(1, 1 << n) for v in range(u+1, 1 << n)]
    for u, v in todos:
        sub = frozenset((u, v, u ^ v))
        if sub in vis: continue
        vis.add(sub); key, sg, o = canon(n, u, v)
        if key not in tablas: tablas[key] = (len(tablas), bfs(n, 2, meta_de(n, key)))
        U.append(u); V.append(v); SG.append(sg); ORD.append(o); TI.append(tablas[key][0])
    D = np.stack([tablas[k][1] for k in sorted(tablas, key=lambda k: tablas[k][0])])
    return (np.array(U), np.array(V), np.array(SG), np.array(ORD), np.array(TI), D), list(tablas), T()-t0

@njit
def valores(A, n, U, V, SG, ORD, TI, D):
    m = len(U); out = np.empty(m, np.int8)
    for p in range(m):
        c = 0
        for k in range(n):
            r = ORD[p, k]; x = A[r]; a = 0; b = 0; y = x & U[p]
            while y: a ^= 1; y &= y-1
            y = x & V[p]
            while y: b ^= 1; y &= y-1
            c += SG[p, a | b << 1]*4**k
        out[p] = D[TI[p], c]
    return out

def filas(A, n):
    f = sum(A[i] != 1 << i for i in range(n)); At = [sum(((A[i] >> j) & 1) << i for i in range(n)) for j in range(n)]
    return max(f, sum(At[i] != 1 << i for i in range(n)))
def rango(f):
    b = []
    for x in f:
        for y in b: x = min(x, x ^ y)
        if x: b.append(x)
    return len(b)
def matrices(n, M, fam, r):
    out = []
    for _ in range(M):
        if fam == 'uniforme':
            while True:
                A = [r.getrandbits(n) for _ in range(n)]
                if rango(A) == n: break
        else:
            A = [1 << i for i in range(n)]
            for _ in range(2*n): i, j = r.sample(range(n), 2); A[i] ^= A[j]
        out.append(np.array(A, np.int64))
    return out

@njit
def decide(Vals, orden, ts):
    """Vals[m, p]; para cada matriz y umbral t: consulta en 'orden' hasta superar t. Devuelve consultas."""
    q = 0
    for i in range(Vals.shape[0]):
        for t in ts:
            for p in orden:
                q += 1
                if Vals[i, p] > t: break
    return q

if PARTE == 'gl4':
    # exacto en GL(4,2) y GL(5,2) no: 20.160 matrices con su distancia real (BFS de b1_gauss)
    from collections import deque
    for n in (3, 4):
        root = tuple(1 << i for i in range(n)); dist = {root: 0}; q = deque([root])
        while q:
            a = q.popleft()
            for i in range(n):
                for j in range(n):
                    if i != j:
                        b = list(a); b[i] ^= b[j]; b = tuple(b)
                        if b not in dist: dist[b] = dist[a]+1; q.append(b)
        PP, kp, _ = proyecciones(n, True); PX, kx, _ = proyecciones(n)
        sp = sx = sf = ex_p = ex_x = mej = 0
        for a, dd in dist.items():
            A = np.array(a, np.int64); vp = int(valores(A, n, *PP).max()); vx = int(valores(A, n, *PX).max()); f = filas(a, n)
            assert vx <= dd and vp <= vx
            sp += max(vp, f); sx += max(vx, f); sf += f; ex_p += max(vp, f) == dd; ex_x += max(vx, f) == dd; mej += vx > vp
        m = len(dist)
        P(f'GL({n},2) exacto, {m} matrices: distancia media {sum(dist.values())/m:.3f}; cota media filas/col {sf/m:.3f}, +parejas {sp/m:.3f}, +XOR {sx/m:.3f}; '
          f'exacta {ex_p}/{m} con parejas y {ex_x}/{m} con XOR; XOR mejora a parejas en {mej}/{m}; tablas: parejas {len(kp)}, XOR {len(kx)} orbitas para {len(PX[0])} subespacios')
    # [107] comprobacion directa de d(XQ,PQ) = d(X,P) con BFS separados (n=4, todas las P de rango 2)
    n = 4; mal = 0; cuantas = 0
    for u in range(1, 16):
        for v in range(1, 16):
            if u == v: continue
            gP = sum(((u >> r & 1) | (v >> r & 1) << 1)*4**r for r in range(n)); dP = bfs(n, 2, gP)
            gQ = sum(((u >> r & 1) | ((u ^ v) >> r & 1) << 1)*4**r for r in range(n)); dQ = bfs(n, 2, gQ)   # Q: (u,v)->(u,u^v)
            for c in range(256):
                dg = [(c >> 2*r) & 3 for r in range(n)]; c2 = sum(((x & 1) | (((x & 1) ^ (x >> 1)) << 1))*4**r for r, x in enumerate(dg))
                mal += dP[c] != dQ[c2]; cuantas += 1
    P(f'[107] d(XQ,PQ) = d(X,P) comprobado en {cuantas} pares (X,P) de 4 bits con BFS separados: fallos {mal}')

if PARTE in ('n6', 'n8'):
    n = int(PARTE[1]); r = random.Random(104 + n)
    PP, kp, tp = proyecciones(n, True); PX, kx, tx = proyecciones(n)
    P(f'{n} bits: {len(PP[0])} parejas (1 tabla), {len(PX[0])} subespacios de dimension 2 = (2^n-1)(2^n-2)/6 = {(2**n-1)*(2**n-2)//6}, '
      f'{len(kx)} tablas (orbitas) de {(2**n-1)*(2**n-2)} estados cada una; preparacion XOR {tx:.2f} s (numba, incluye compilar)')
    for fam in ('uniforme', 'palabras'):
        Mt = matrices(n, 300, fam, r); Mv = matrices(n, 300, fam, r)
        valores(Mv[0], n, *PP); valores(Mv[0], n, *PX)   # calentar numba antes de medir
        t0 = T(); VP = np.array([valores(A, n, *PP) for A in Mv]); t1 = T(); VX = np.array([valores(A, n, *PX) for A in Mv]); t2 = T()
        fl = np.array([filas(list(A), n) for A in Mv]); bp = np.maximum(VP.max(1), fl); bx = np.maximum(VX.max(1), fl)
        P(f'  {fam:9s}: XOR mejora a parejas en {int((VX.max(1) > VP.max(1)).sum())}/300, a parejas+filas/col en {int((bx > bp).sum())}/300; '
          f'cota media filas/col {fl.mean():.2f}, parejas {bp.mean():.2f}, XOR {bx.mean():.2f}' + (f', palabra de {2*n} puertas (cota superior)' if fam == 'palabras' else '') +
          f'; tiempo por matriz parejas {1e6*(t1-t0)/300:.0f} us, XOR {1e6*(t2-t1)/300:.0f} us')
        # [106] orden de consulta, solo sobre las XOR (las parejas son todas equivalentes por simetria)
        VT = np.array([valores(A, n, *PX) for A in Mt]); ts = np.arange(11)
        score = (VT == VT.max(1, keepdims=True)).sum(0); apr = np.argsort(-score, kind='stable').astype(np.int64)
        fijo = np.arange(len(PX[0]), dtype=np.int64); azar = np.array(r.sample(range(len(fijo)), len(fijo)), np.int64)
        orac = int(sum(1 if VX[i].max() > t else len(fijo) for i in range(300) for t in ts))
        for nom, o in (('fijo', fijo), ('azar', azar), ('aprendido', apr)):
            decide(VX, o, ts); t0 = T()
            for _ in range(5): q = decide(VX, o, ts)
            P(f'      [106] {nom:9s}: {300*11} decisiones, {q} consultas, {1e3*(T()-t0)/5:.2f} ms   (oraculo {orac})')

if PARTE == 'tres6':
    # rival: proyeccion a TRES columnas de la identidad (una tabla, renombrando cables), n = 6
    n = 6; r = random.Random(110); t0 = T(); d3 = bfs(n, 3, sum(x*8**i for i, x in enumerate([1, 2, 4, 0, 0, 0]))); tp = T()-t0
    P(f'tabla de tres columnas: {int((d3 >= 0).sum())} estados = (2^6-1)(2^6-2)(2^6-4) = {63*62*60}; preparacion {tp:.2f} s')
    from itertools import combinations
    PX, kx, _ = proyecciones(n); PP, _, _ = proyecciones(n, True); T3 = list(combinations(range(n), 3))
    def b3(A):
        m = 0
        for c in T3:
            o = list(c)+[k for k in range(n) if k not in c]
            m = max(m, int(d3[sum((((A[rw] >> c[0]) & 1) | ((A[rw] >> c[1]) & 1) << 1 | ((A[rw] >> c[2]) & 1) << 2)*8**i for i, rw in enumerate(o))]))
        return m
    for fam in ('uniforme', 'palabras'):
        Mv = matrices(n, 300, fam, r); x2 = np.array([valores(A, n, *PX).max() for A in Mv]); p2 = np.array([valores(A, n, *PP).max() for A in Mv]); x3 = np.array([b3(A) for A in Mv])
        P(f'  {fam:9s}: media parejas {p2.mean():.2f}, XOR-2 {x2.mean():.2f}, ternas {x3.mean():.2f}; XOR-2 > ternas en {int((x2 > x3).sum())}/300, ternas > XOR-2 en {int((x3 > x2).sum())}/300')
P('documento: 600 matrices, 155 cotas mejoradas (25,8 %), 6.600 decisiones, orden aprendido sin ventaja de tiempo, preparacion 8 bits 38,48 s')
