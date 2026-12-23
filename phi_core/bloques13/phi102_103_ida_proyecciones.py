"""PHI-102..103 -- RECONSTRUCCION NUESTRA (23-12-2026), NO es el programa original (no existe).
Documento: 20 circuitos de 5 bits; 28.800 -> 3.330 consultas de cotas (-88,44 %), 123,86 -> 78,56 ms
con preparacion (-36,57 %); 9.300 estados proyectados frente a ~10 millones.
Lo que reconstruimos: IDA* sobre GL(5,2) (puerta = fila_i ^= fila_j, 20 puertas) con la cota
L(A) = max de 10 proyecciones a parejas de columnas (una tabla de 930 estados, renombrando cables).
  'todas'      : consulta las 10 cotas en cada nodo generado (la receta de base).
  'perezosa'   : orden fijo, para en cuanto una cota basta para podar.
  'adaptativa' : perezosa + mover al frente la ultima cota que podo (nuestra lectura de 'adaptativo').
  'filas+ad'   : primero la cota gratuita de filas distintas (no cuenta como consulta), luego 'adaptativa'.
Rival fuerte: busqueda bidireccional en anchura SIN tablas (cuenta expansiones y tiempo).
SUPUESTOS NUESTROS (marcados [S]):
 [S1] objetivos: palabras de L puertas al azar (variantes L=6, 8, 10) y semillas 102/103/42.
 [S2] 'consulta' = una lectura de tabla de proyeccion; el nodo raiz tambien cuenta.
 [S3] IDA* empieza en el umbral L(A) y sube de 1 en 1; evita deshacer la ultima puerta.
 [S4] tiempo = proceso Python, incluye construir la tabla (preparacion) en todas las variantes.
Uso: python phi102_103_ida_proyecciones.py L [L ...]  (escribe salidas/phi102_103_L<L>.txt; por defecto 6 8 10)"""
import random, sys, os
from collections import deque
from time import process_time as C
n = 5; OPS = [(i, j) for i in range(n) for j in range(n) if i != j]; ROOT = tuple(1 << i for i in range(n))
PARES = [(a, b) for a in range(n) for b in range(a+1, n)]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salidas'); os.makedirs(OUT, exist_ok=True)
LS = [int(x) for x in sys.argv[1:]] or [6, 8, 10]
F = open(os.path.join(OUT, 'phi102_103_L'+'_'.join(map(str, LS))+'.txt'), 'w')
def P(*a): print(*a, flush=True); print(*a, file=F, flush=True)

def tabla():
    """BFS en el espacio proyectado de la pareja (0,1): matrices n x 2 de rango 2."""
    r = (1, 2)+(0,)*(n-2); d = {r: 0}; q = deque([r])
    while q:
        a = q.popleft()
        for i, j in OPS:
            if a[j]:
                b = list(a); b[i] ^= b[j]; b = tuple(b)
                if b not in d: d[b] = d[a]+1; q.append(b)
    return d
ORD = [[c1, c2]+[k for k in range(n) if k != c1 and k != c2] for c1, c2 in PARES]
def consulta(a, k, d):
    c1, c2 = PARES[k]; return d[tuple((a[r] >> c1 & 1) | (a[r] >> c2 & 1) << 1 for r in ORD[k])]
def filas(a): return sum(a[i] != ROOT[i] for i in range(n))

def ida(t, d, modo, acc):
    orden = list(range(10))
    def poda(a, m):   # True si la cota supera el margen m; acc[1] cuenta consultas
        if modo == 'filas+ad' and filas(a) > m: return True
        if modo == 'todas':
            acc[1] += 10; return max(consulta(a, k, d) for k in range(10)) > m
        for p, k in enumerate(orden):
            acc[1] += 1
            if consulta(a, k, d) > m:
                if modo != 'perezosa' and p: orden.insert(0, orden.pop(p))
                return True
        return False
    def dfs(a, g, lim, prev):
        acc[0] += 1
        if poda(a, lim-g): return False
        if a == ROOT: return True
        for op in OPS:
            if op == prev: continue
            i, j = op; b = list(a); b[i] ^= b[j]
            if dfs(tuple(b), g+1, lim, op): return True
        return False
    lim = max(consulta(t, k, d) for k in range(10)); acc[1] += 10
    while not dfs(t, 0, lim, None): lim += 1
    return lim

def bidir(t, acc):
    """rival: anchura desde los dos extremos (puertas autoinversas), expande la frontera menor"""
    if t == ROOT: return 0
    A, B = {ROOT: 0}, {t: 0}; fa, fb = [ROOT], [t]
    while True:
        X, Y, f = (A, B, fa) if len(fa) <= len(fb) else (B, A, fb); nx = []
        for s in f:
            for i, j in OPS:
                acc[0] += 1; b = list(s); b[i] ^= b[j]; b = tuple(b)
                if b in Y: return X[s]+1+Y[b]
                if b not in X: X[b] = X[s]+1; nx.append(b)
        if X is A: fa = nx
        else: fb = nx

def objetivos(s, L):
    r = random.Random(s); out = []
    for _ in range(20):
        a = list(ROOT)
        for _ in range(L): i, j = r.choice(OPS); a[i] ^= a[j]
        out.append(tuple(a))
    return out

if __name__ == '__main__':
    t0 = C(); d = tabla(); prep = C()-t0
    P(f'[103] estados de la tabla de una pareja: {len(d)}; formula (2^n-1)(2^n-2) = {(2**n-1)*(2**n-2)}; x10 parejas = {10*len(d)}')
    tot = 1
    for k in range(n): tot *= 2**n-2**k
    P(f'[103] |GL(5,2)| = {tot}; las 10 tablas guardan {10*len(d)} (si se guardan por separado) o {len(d)} (una sola, renombrando cables); preparacion {1000*prep:.1f} ms')
    MOD = ('todas', 'perezosa', 'adaptativa', 'filas+ad')
    for L in LS:
        for s in (102, 103, 42):
            ob = objetivos(s, L); fila = []; ref = None
            for m in MOD:
                acc = [0, 0]; t1 = C(); dist = [ida(t, d, m, acc) for t in ob]; tt = C()-t1+prep
                if ref is None: ref = dist
                assert dist == ref
                fila.append((m, acc[0], acc[1], 1000*tt))
            ab = [0]; t1 = C(); db = [bidir(t, ab) for t in ob]; tb = C()-t1; assert db == ref, (db, ref)
            base = fila[0][2]
            P(f'L={L:2d} semilla {s:3d}: distancia media {sum(ref)/20:.2f}; nodos IDA* {fila[0][1]}')
            for m, nd, q, tt in fila: P(f'    {m:11s} consultas {q:7d} ({100*(1-q/base):6.2f} % menos)  {tt:8.1f} ms (con preparacion)')
            P(f'    rival bidireccional sin tablas: {ab[0]} puertas aplicadas, {1000*tb:8.1f} ms')
    P('documento: 28.800 -> 3.330 consultas (-88,44 %), 123,86 -> 78,56 ms (-36,57 %)')
