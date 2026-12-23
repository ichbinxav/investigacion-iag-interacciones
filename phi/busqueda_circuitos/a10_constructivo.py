"""Rival sin busqueda para PHI-11..21: (1) plegar cualquier programa a ax+b; (2) construir una
palabra de x+1, 2x, 3x con formula: a=2^i 3^j (tabla de logaritmos) y b repartido en cifras
de mayor a menor (Horner). No garantiza la mas corta: se mide cuanto se aleja del optimo."""
import sys, random, statistics as st
from time import process_time as C
sys.path.insert(0, sys.argv[1])
from a4_bidireccional import tabla, p, OPS
def exponentes(p, tope):
    d = {}
    for n in range(tope+1):
        for i in range(n+1):
            a = pow(2, i, p)*pow(3, n-i, p) % p; d.setdefault(a, []).append((i, n-i))
    return d
EXP = exponentes(p, 24)
def ordenes(i, j): return {(2,)*i+(3,)*j, (3,)*j+(2,)*i}
PLAN = {}
for a, l in EXP.items():
    v = []
    for i, j in l[:6]:
        for o in ordenes(i, j):
            w = [1]
            for m in reversed(o): w.append(w[-1]*m)
            v.append((len(o), o, w[::-1]))          # w[k] = peso de sumar 1 antes del paso k
    PLAN[a] = v
def construye(a, b):
    """mejor de unos pocos planes; b + k*p con k=0..3"""
    best = None
    for n, o, w in PLAN.get(a, ()):
        for B in (b, b+p, b+2*p, b+3*p):
            c = []; r = B
            for x in w: q, r = divmod(r, x); c.append(q)
            t = n+sum(c)
            if best is None or t < best[0]: best = (t, o, c)
    return best
def ejecuta(o, c, x):
    for k in range(len(o)):
        x = (x+c[k])*o[k] % p
    return (x+c[len(o)]) % p
D, _ = tabla(); r = random.Random(0); alc = 0; fila = []
t = C()
obj = []
while len(obj) < 3000:
    a, b = r.randrange(1, p), r.randrange(p)
    if D[a*p+b] >= 0: obj.append((a, b))
t = C(); s = [construye(a, b) for a, b in obj]; t = C()-t
for (a, b), z in zip(obj, s):
    if z is None: continue
    x = r.randrange(p); assert ejecuta(z[1], z[2], x) == (a*x+b) % p; fila.append((z[0], int(D[a*p+b])))
print(f'objetivos al azar resueltos {len(fila)}/{len(obj)}; largo construido {st.mean(x for x, _ in fila):.2f}, optimo {st.mean(y for _, y in fila):.2f}, optimos {100*sum(x == y for x, y in fila)/len(fila):.1f} %; {1e6*t/len(obj):.0f} us cada uno')
r = random.Random(42); obj = []
for _ in range(40):
    z = (1, 0)
    for _ in range(12): ga, gb = OPS[r.randrange(3)]; z = (ga*z[0] % p, (ga*z[1]+gb) % p)
    obj.append(z)
t = C(); s = [construye(*z) for z in obj]; t = C()-t; o = [int(D[a*p+b]) for a, b in obj]
print('los 40 objetivos de PHI-21: largo construido', sum(z[0] for z in s), 'optimo', sum(o), 'optimos', sum(z[0] == y for z, y in zip(s, o)), f'/40; {1000*t:.2f} ms en total')
# Tiempo de EJECUTAR: programa primitivo, con macros y plegado, sobre muchos x
from a1_lib import bfs_prog
P3, P6 = bfs_prog(31)
r = random.Random(41); est = list(P3); ob = [r.choice(est) for _ in range(200)]
xs = list(range(31))*4
def corre(progs):
    t = C(); s = 0
    for pr in progs:
        for x in xs:
            for a, b in pr: x = (a*x+b) % 31
            s += x
    return C()-t, s
A = [P3[z] for z in ob]; B = [P6[z] for z in ob]; F = [[z] for z in ob]; R = [[], [], []]
for _ in range(9):
    v = [corre(q) for q in (A, B, F)]; assert len({x[1] for x in v}) == 1
    for k in range(3): R[k].append(v[k][0])
for nom, q, z in zip(('primitivas', 'con macros', 'plegado ax+b'), (A, B, F), R): print(f'ejecutar 200 programas x 124 entradas, {nom:13s}: {sum(map(len, q)):>5d} pasos, {1000*st.median(z):.1f} ms')
