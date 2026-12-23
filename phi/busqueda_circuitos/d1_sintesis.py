"""Rivales fuertes para sintesis XOR/CNOT sin tablas: Gauss, Patel-Markov-Hayes (PMH),
el mejor Gauss entre A, traspuesta, inversa y ordenes de pivote, y voraz por peso de A y A^-1.
modo 4: exacto frente al optimo en TODA GL(4,2). modo 8: matrices al azar y palabras cortas."""
import sys, random, statistics as st
from itertools import permutations
from math import log
from time import process_time as C
sys.path.insert(0, sys.argv[1])
from b1_gauss import bfs, trans, inversa, gauss
from b6_cotas_lib import rango
def pmh(a, n, m):
    def baja(a):
        x = 0
        for s in range(0, n, m):
            cols = range(s, min(s+m, n)); mask = sum(1 << c for c in cols); pat = {}
            for r in range(s, n):
                v = a[r] & mask
                if not v: continue
                if v in pat: a[r] ^= a[pat[v]]; x += 1
                else: pat[v] = r
            for c in cols:
                diag = a[c] >> c & 1
                for r in range(c+1, n):
                    if a[r] >> c & 1:
                        if not diag: a[c] ^= a[r]; x += 1; diag = 1
                        a[r] ^= a[c]; x += 1
        return x
    a = list(a); x = baja(a); a = list(trans(a, n)); x += baja(a); assert a == [1 << i for i in range(n)]; return x
def pmh_mejor(a, n):
    f = (a, trans(a, n)); i = inversa(a, n); f += (i, trans(i, n))
    return min(pmh(z, n, m) for z in f for m in (1, 2, 3))
def gauss_mejor(a, n, ords):
    i = inversa(a, n); f = (a, trans(a, n), i, trans(i, n))
    return min(gauss(z, n, 'suma', c, 'dos', o) for z in f for o in ords for c in ('primera', 'ligera'))
LG = [0.0]+[log(k) for k in range(1, 65)]
def voraz(a, n, r, tope=None):
    """baja  suma log(peso de filas y columnas de A y A^-1); acepta mesetas un numero limitado de veces"""
    tope = tope or 6*n; I = [1 << i for i in range(n)]
    A = list(a); At = list(trans(a, n)); B = list(inversa(a, n)); Bt = list(trans(B, n)); ops = 0
    pc = lambda x: x.bit_count()
    while A != I:
        # si es permutacion: 3 XOR por intercambio
        if all(pc(x) == 1 for x in A):
            vis = set(); c = 0
            for i in range(n):
                if i not in vis:
                    c += 1; j = i
                    while j not in vis: vis.add(j); j = A[j].bit_length()-1
            return ops+3*(n-c)
        if ops > tope: return None
        best = []; bv = 1e9
        for i in range(n):
            for j in range(n):
                if i != j:
                    # fila: A_i ^= A_j ; en A^-1 columna j ^= columna i
                    v = LG[pc(A[i] ^ A[j])]-LG[pc(A[i])]+LG[pc(Bt[j] ^ Bt[i])]-LG[pc(Bt[j])]
                    w = LG[pc(At[i] ^ At[j])]-LG[pc(At[i])]+LG[pc(B[j] ^ B[i])]-LG[pc(B[j])]
                    for q, val in ((0, v), (1, w)):
                        if val < bv-1e-9: bv = val; best = [(q, i, j)]
                        elif val < bv+1e-9: best.append((q, i, j))
        q, i, j = r.choice(best); ops += 1
        if q == 0:
            for c in range(n):
                if A[j] >> c & 1: At[c] ^= 1 << i
            A[i] ^= A[j]
            for c in range(n):
                if Bt[i] >> c & 1: B[c] ^= 1 << j
            Bt[j] ^= Bt[i]
        else:
            for c in range(n):
                if At[j] >> c & 1: A[c] ^= 1 << i
            At[i] ^= At[j]
            for c in range(n):
                if B[i] >> c & 1: Bt[c] ^= 1 << j
            B[j] ^= B[i]
    return ops
def voraz_k(a, n, r, k): 
    v = [voraz(a, n, r) for _ in range(k)]; v = [x for x in v if x is not None]; return min(v) if v else gauss(a, n, 'suma', 'primera', 'jordan', range(n))
def tabla(M, n, ords, ref=None, k=8):
    r = random.Random(1); base = tuple(range(n))
    fs = {'Gauss de libro (intercambio = 3)': lambda a: gauss(a, n, 'swap3', 'primera', 'jordan', base), 'Gauss sumando fila': lambda a: gauss(a, n, 'suma', 'primera', 'jordan', base),
          'PMH, mejor bloque y de 4 formas': lambda a: pmh_mejor(a, n), f'mejor Gauss (4 formas x {len(ords)} ordenes)': lambda a: gauss_mejor(a, n, ords),
          'voraz, 1 intento': lambda a: voraz_k(a, n, r, 1), f'voraz, {k} intentos': lambda a: voraz_k(a, n, r, k)}
    for nom, f in fs.items():
        t = C(); v = [f(a) for a in M]; t = C()-t; ex = ''
        if ref: ex = f' sobre el optimo +{100*(sum(v)/sum(ref)-1):.1f} %, optimos {100*sum(x == y for x, y in zip(v, ref))/len(v):.1f} %'; assert all(x >= y for x, y in zip(v, ref))
        print(f'  {nom:38s} total {sum(v):>7d} media {st.mean(v):6.3f}{ex}  {1e6*t/len(M):8.1f} us por circuito', flush=True)
if __name__ == '__main__':
    if sys.argv[2] == '4':
        for n in (3, 4):
            Dn, _ = bfs(n); M = list(Dn); 
            if n == 4: M = random.Random(4).sample(M, 2500)
            ref = [Dn[a] for a in M]; print(f'GL({n},2): {len(M)} matrices, optimo {sum(ref)}, media {st.mean(ref):.3f}'); tabla(M, n, list(permutations(range(n))), ref)
    else:
        n = 8; r = random.Random(8); M = []
        while len(M) < 40:
            a = tuple(r.getrandbits(n) for _ in range(n))
            if rango(a) == n: M.append(a)
        ords = [tuple(r.sample(range(n), n)) for _ in range(24)]
        print('8 bits, 40 matrices al azar'); tabla(M, n, ords, None, 20)
