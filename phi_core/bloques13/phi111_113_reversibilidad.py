"""PHI-111..113 -- RECONSTRUCCION NUESTRA (23-12-2026), NO es el programa original (no existe).
Documento: 300 busquedas reversibles en aritmetica, logica y permutaciones; 826.836 -> 129.348
evaluaciones INCLUYENDO aprendizaje (-84,36 %); 160,5 -> 32,2 ms; 'inversas por tablas'.
Mecanismo reconstruido: (1) OBSERVAR cada operador sobre todo el conjunto (cuesta |X| evaluaciones por
operador) y COMPROBAR que es biyectivo (la propiedad: reversibilidad); (2) construir su inverso por tabla;
(3) usar el inverso para buscar desde los dos extremos (bidireccional).
  base       : anchura en una direccion, desde el inicio hasta el objetivo.
  reversible : aprender inversos (cobrado) + bidireccional.
  rival 'mapa': UNA anchura completa desde el inicio y luego leer las 100 distancias (solo vale si el
                inicio es siempre el mismo); se cobra entera.
Evaluacion = aplicar un operador a un estado.  Se comprueba que las tres dan la misma distancia.
SUPUESTOS NUESTROS [S]:
 [S1] 300 = 3 mundos x 100 busquedas; semilla 111.
 [S2] Variante 'grupo' (la de busqueda_circuitos/e1_reversibles.py): estado = permutacion compuesta,
      inicio = identidad. Mundos: afin mod 31 (x+1, 2x, 3x), puertas NOT/CNOT/Toffoli de 3 bits,
      S7 con trasposicion y ciclo.
 [S3] Variante 'elementos': estado = un elemento, inicio Y objetivo al azar (alcanzable). Mundos:
      x -> x+1, 2x, 3x mod 1009; registro de 8 bits con NOT(bit0), CNOT(i -> i+1) y Toffoli(i, i+1 -> i+2)
      ciclicos; S8 como permutaciones con trasposicion (01) y ciclo (largo).  Aqui el 'mapa' se rehace
      por cada inicio distinto.
 [S4] Variante 'grande': como 'elementos' con mod 10007, registro de 10 bits y S8 con tres generadores.
Uso: python phi111_113_reversibilidad.py grupo|elementos|grande [mundos, p.ej. 01 o 2]"""
import sys, os, random, statistics as st
from collections import deque
from time import process_time as C
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salidas'); os.makedirs(OUT, exist_ok=True)
VAR = sys.argv[1] if len(sys.argv) > 1 else 'grupo'
SEL = sys.argv[2] if len(sys.argv) > 2 else '012'
F = open(os.path.join(OUT, f'phi111_113_{VAR}' + ('' if SEL == '012' else '_'+SEL) + '.txt'), 'w')
def P(*a): print(*a, flush=True); print(*a, file=F, flush=True)

def afin(p): return [tuple((a*x+b) % p for x in range(p)) for a, b in ((1, 1), (2, 0), (3, 0))]
def logica3():
    g = [tuple(x ^ (1 << t) for x in range(8)) for t in range(3)]
    g += [tuple(x ^ ((x >> c & 1) << t) for x in range(8)) for c in range(3) for t in range(3) if c != t]
    return g+[tuple(x ^ (((x >> a) & (x >> b) & 1) << t) for x in range(8)) for t, a, b in ((0, 1, 2), (1, 0, 2), (2, 0, 1))]
def registro(b):
    N = 1 << b; g = [tuple(x ^ 1 for x in range(N))]
    g += [tuple(x ^ ((x >> i & 1) << ((i+1) % b)) for x in range(N)) for i in range(b)]
    return g+[tuple(x ^ (((x >> i) & (x >> ((i+1) % b)) & 1) << ((i+2) % b)) for x in range(N)) for i in range(b)]
def sim(m, tres=False):
    g = [(1, 0)+tuple(range(2, m)), tuple(range(1, m))+(0,)]
    return g+[(0, 2, 1)+tuple(range(3, m))] if tres else g

# --- en la variante 'grupo' el estado es una permutacion; en las otras, un entero
def ap_grupo(g, s): return tuple([g[x] for x in s])
def ap_elem(g, s): return g[s]

def aprende_inversos(G):
    """observa cada operador en todo el conjunto (|X| evaluaciones), comprueba biyeccion y lo invierte"""
    Gi = []; e = 0
    for g in G:
        r = [None]*len(g)
        for x in range(len(g)):
            e += 1; y = g[x]
            assert r[y] is None, 'no es reversible'
            r[y] = x
        Gi.append(tuple(r))
    return Gi, e

def una(G, ap, s0, t):
    if s0 == t: return 0, 0
    d = {s0: 0}; q = deque([s0]); e = 0
    while q:
        s = q.popleft()
        for g in G:
            e += 1; u = ap(g, s)
            if u not in d:
                d[u] = d[s]+1
                if u == t: return d[u], e
                q.append(u)
def bi(G, Gi, ap, s0, t):
    if s0 == t: return 0, 0
    A, B, fa, fb = {s0: 0}, {t: 0}, [s0], [t]; e = 0
    while True:
        X, Y, f, H = (A, B, fa, G) if len(fa) <= len(fb) else (B, A, fb, Gi); nx = []; best = None
        for s in f:
            for g in H:
                e += 1; u = ap(g, s)
                if u in Y: best = X[s]+1+Y[u] if best is None else min(best, X[s]+1+Y[u])
                if u not in X: X[u] = X[s]+1; nx.append(u)
        if best is not None: return best, e      # termina la capa entera: distancia exacta
        if X is A: fa = nx
        else: fb = nx
def mapa(G, ap, s0):
    d = {s0: 0}; q = deque([s0]); e = 0
    while q:
        s = q.popleft()
        for g in G:
            e += 1; u = ap(g, s)
            if u not in d: d[u] = d[s]+1; q.append(u)
    return d, e

r = random.Random(111)
if VAR == 'grupo': MUN = (('aritmetica afin mod 31', afin(31)), ('logica 3 bits', logica3()), ('permutaciones S7', sim(7)))
elif VAR == 'elementos': MUN = (('aritmetica mod 1009', afin(1009)), ('registro 8 bits', registro(8)), ('permutaciones S8', sim(8)))
else: MUN = (('aritmetica mod 10007', afin(10007)), ('registro 10 bits', registro(10)), ('permutaciones S8 (3 gen.)', sim(8, True)))
ap = ap_grupo if VAR == 'grupo' else ap_elem
MUN = [m for k, m in enumerate(MUN) if str(k) in SEL]
TOT = {}
for nom, G in MUN:
    if VAR == 'grupo':
        s0 = tuple(range(len(G[0]))); D, _ = mapa(G, ap, s0); casos = [(s0, r.choice(list(D))) for _ in range(100)]; ref = [D[t] for _, t in casos]
    else:
        # el conjunto es transitivo (se comprueba con una anchura); inicio y objetivo uniformes
        S8 = 'S8' in nom; s1 = tuple(range(8)) if S8 else 0; D, _ = mapa(G, ap_grupo if S8 else ap_elem, s1)
        assert len(D) == (40320 if S8 else len(G[0])), 'no transitivo'
        est = list(D); casos = [(r.choice(est), r.choice(est)) for _ in range(100)]; ref = None
    apx = ap_grupo if (VAR == 'grupo' or 'S8' in nom) else ap_elem
    res = {}
    t0 = C(); v = [una(G, apx, s, t) for s, t in casos]; res['una direccion'] = (sum(x[1] for x in v), C()-t0)
    if ref is None: ref = [x[0] for x in v]
    assert [x[0] for x in v] == ref
    t0 = C(); Gi, el = aprende_inversos(G); v = [bi(G, Gi, apx, s, t) for s, t in casos]
    res['reversible (aprender + bidireccional)'] = (el+sum(x[1] for x in v), C()-t0); assert [x[0] for x in v] == ref, 'bidireccional no exacta'
    t0 = C(); em = 0; cache = {}
    for (s, t), d0 in zip(casos, ref):
        if s not in cache: cache[s], e = mapa(G, apx, s); em += e
        assert cache[s][t] == d0
    res['rival mapa (una anchura por inicio)'] = (em, C()-t0)
    P(f'{nom}: {len(G)} operadores, conjunto {len(G[0])}, distancia media {st.mean(ref):.2f}; aprender inversos cuesta {el}')
    for k, (e, tt) in res.items():
        TOT.setdefault(k, [0, 0]); TOT[k][0] += e; TOT[k][1] += tt; P(f'    {k:40s} {e:>10d} evaluaciones {1000*tt:9.1f} ms')
b = TOT['una direccion'][0]
for k, (e, tt) in TOT.items(): P(f'TOTAL {k:40s} {e:>10d} evaluaciones ({100*(1-e/b):6.2f} % menos) {1000*tt:9.1f} ms')
P('documento: 826.836 -> 129.348 evaluaciones (-84,36 %), 160,5 -> 32,2 ms')
