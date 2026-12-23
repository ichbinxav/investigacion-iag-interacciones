"""PHI-108..110: 40 distancias optimas de ocho bits con el mapa de 52.277 estados (bola de radio 3).
¿Hasta donde llega? ¿Se pueden sacar los circuitos completos? ¿Hacia falta buscar?"""
import sys, random, statistics as st
from time import process_time as C
sys.path.insert(0, sys.argv[1])
from b1_gauss import trans, gauss
from d1_sintesis import pmh_mejor, gauss_mejor
from b6_cotas_lib import rango
from b1_gauss import inversa
n = 8; OPS = [(i, j) for i in range(n) for j in range(n) if i != j]; ROOT = tuple(1 << i for i in range(n))
def mv(a, i, j): b = list(a); b[i] ^= b[j]; return tuple(b)
def bola(t, R):
    d = {t: None}; f = [t]; e = 0; caps = [1]
    for _ in range(R):
        g = []
        for a in f:
            for o in OPS:
                e += 1; b = mv(a, *o)
                if b not in d: d[b] = (a, o); g.append(b)
        f = g; caps.append(len(g))
    return d, e
t = C(); M, e = bola(ROOT, 3); tm = C()-t; print(f'mapa: {len(M)} estados, {e} transiciones, {tm:.3f} s CPU (documento 2,175 s con las 40 distancias)')
def optimo(t):
    """capas desde el objetivo hasta tocar la bola; devuelve el circuito entero o None si d>6"""
    d = {t: None}; f = [t]; e = 0; hit = t if t in M else None; k = 0
    while hit is None and k < 3:
        g = []; k += 1
        for a in f:
            for o in OPS:
                e += 1; b = mv(a, *o)
                if b not in d:
                    d[b] = (a, o); g.append(b)
                    if b in M: hit = b; break
            if hit is not None: break
        f = g
    if hit is None: return None, e
    ida = []; x = hit
    while d[x]: x, o = d[x]; ida.append(o)
    ida.reverse(); x = hit                      # de t a hit
    while M[x]: x, o = M[x]; ida.append(o)      # de hit a la identidad (cada puerta es su propia inversa)
    return ida, e
r = random.Random(108)
for L in (4, 5, 6):
    obj = []
    for _ in range(40):
        a = ROOT
        for _ in range(L): a = mv(a, *r.choice(OPS))
        obj.append(a)
    t = C(); S = [optimo(a) for a in obj]; ts = C()-t; ok = 0
    for a, (c, _) in zip(obj, S):
        for o in c: a = mv(a, *o)
        ok += a == ROOT
    opt = [len(c) for c, _ in S]; ords = [tuple(range(n)), tuple(range(n))[::-1]]+[tuple(r.sample(range(n), n)) for _ in range(6)]
    t = C(); g1 = [gauss(a, n, 'suma', 'primera', 'jordan', ords[0]) for a in obj]; t1 = C()-t
    t = C(); g2 = [gauss_mejor(a, n, ords) for a in obj]; t2 = C()-t; t = C(); p = [pmh_mejor(a, n) for a in obj]; t3 = C()-t
    print(f'palabras de {L}: circuitos completos y comprobados {ok}/40, puertas optimas {sum(opt)}, transiciones {sum(e for _, e in S)}, {1000*ts:.0f} ms;'
          f' Gauss suma {sum(g1)} ({sum(x == y for x, y in zip(g1, opt))}/40 optimos, {1000*t1:.1f} ms); mejor Gauss 4x8 {sum(g2)} ({sum(x == y for x, y in zip(g2, opt))}/40, {1000*t2:.0f} ms); PMH {sum(p)} ({sum(x == y for x, y in zip(p, opt))}/40, {1000*t3:.0f} ms)', flush=True)
az = 0; tot = 0; t = C()
while tot < 6:
    a = tuple(r.getrandbits(n) for _ in range(n))
    if rango(a) == n: tot += 1; az += optimo(a)[0] is not None
print(f'matrices de 8 bits al azar resueltas con ese mapa: {az}/{tot} ({C()-t:.1f} s)')
import math
G = math.prod(2**8-2**k for k in range(8)); print(f'|GL(8,2)| = {G:.3e}; la bola de radio 6 tiene como mucho {52277*52277:.2e} matrices: fraccion {52277**2/G:.1e}')
