"""Comprobaciones de 59.md. Uso: 59_comprueba.py 1|2|3|4|5. Aritmetica exacta (Fraction) salvo el caso 4."""
import sys, random
from fractions import Fraction as F
from itertools import product, permutations
from bisect import bisect_right

def cortes(lam, c, bs=(0, 1), tope=60):
    """Cortes arrastrados dentro del intervalo J. None si pasan de tope (sin decidir)."""
    lo, hi = F(min(bs)) / (1 - lam), F(max(bs)) / (1 - lam)
    vistos, cola = set(), [c]
    while cola:
        x = cola.pop()
        if x in vistos or not lo < x < hi: continue
        vistos.add(x)
        if len(vistos) > tope: return None
        cola += [(x - b) / lam for b in bs]
    return sorted(vistos)

def compila(lam, C, c, bs=(0, 1)):
    """Maquina entera: el estado k es el numero de cortes <= x. Devuelve tabla y salida."""
    lo, hi = F(min(bs)) / (1 - lam), F(max(bs)) / (1 - lam)
    B = [lo] + C + [hi]
    med = [(a + b) / 2 for a, b in zip(B, B[1:])]
    return [[bisect_right(C, lam * x + b) for b in bs] for x in med], [int(x >= c) for x in med]

def regla(lam, c):
    """Teorema 3: finita si y solo si la orbita del corte no pisa la zona doble y se repite."""
    a, vistos = lam / (1 - lam), set()
    while c not in vistos:
        if 1 <= c <= a: return False
        if len(vistos) > 3000: return None
        vistos.add(c)
        c = c / lam if c < 1 else (c - 1) / lam
    return True

def caso1():
    tot = fin = mal = sin = pal = 0; oro = 0; ej = {}
    for q in range(3, 12):
        for p in range(q // 2 + 1, q):
            lam = F(p, q)
            if lam.denominator != q or lam <= F(1, 2): continue
            S = {F(r, s) for s in range(1, 13) for r in range(1, int(s / (1 - lam)) + 1)}
            S |= {lam / (1 - lam**2) * lam**k for k in range(3)}
            for c in S:
                if not 0 < c < 1 / (1 - lam): continue
                C, r = cortes(lam, c), regla(lam, c); tot += 1
                sin += r is None; mal += r is not None and (C is not None) != r
                if C is None: continue
                fin += 1; oro += lam**2 + lam >= 1; ej.setdefault(str(lam), []).append((str(c), len(C) + 1))
                T, sal = compila(lam, C, c)
                for x0 in (F(1, 97), F(1), 1 / (1 - lam) - F(1, 97)):
                    for w in product((0, 1), repeat=7):
                        x, k = x0, bisect_right(C, x0)
                        for u in w:
                            x, k = lam * x + u, T[k][u]; pal += 1
                            assert sal[k] == int(x >= c)
    print('pares', tot, 'finitos', fin, 'finitos con lam>=0.618:', oro, 'regla y barrido discrepan', mal, 'sin decidir', sin, 'pasos comparados', pal)
    print({k: v[:6] for k, v in ej.items()})

def caso2():
    """lam=1/2: estados = 1+cortes, contra las clases contadas a fuerza bruta."""
    lam = F(1, 2); n = 0; peor = 0
    for s in range(1, 14):
        for r in range(1, 2 * s):
            c = F(r, s)
            if c.denominator != s: continue
            C = cortes(lam, c); n += 1; peor = max(peor, F(len(C) + 1, 2 * s))
            pts = [F(1, 7919) + F(2 * k, 256) for k in range(256)]
            ps = [w for L in range(7) for w in product((0, 1), repeat=L)]
            def firma(x):
                o = []
                for w in ps:
                    y = x
                    for u in w: y = y / 2 + u
                    o.append(y >= c)
                return tuple(o)
            clases = len({firma(x) for x in pts}) if s <= 7 else None
            # palabras de largo<=6 bastan si la orbita tiene largo<=7
            if clases is not None and clases != len(C) + 1: print('OJO', c, clases, len(C) + 1)
    print('umbrales', n, 'max estados/(2s)', float(peor))

def orden(T, sal):
    """Teorema 5. Devuelve (orden, None), (None, testigo) o (None, 'no minima')."""
    n, m = len(T), len(T[0]); sg = {}; cola = []
    for a in range(n):
        for b in range(n):
            if sal[a] < sal[b]: sg[a, b] = (); cola.append((a, b))
    ant = {}
    for a in range(n):
        for u in range(m): ant.setdefault((T[a][u], u), []).append(a)
    for a, b in cola:
        for u in range(m):
            for x in ant.get((a, u), ()):
                for y in ant.get((b, u), ()):
                    if (x, y) not in sg: sg[x, y] = (u,) + sg[a, b]; cola.append((x, y))
    for a in range(n):
        for b in range(a):
            if (a, b) in sg and (b, a) in sg: return None, (a, b, sg[a, b], sg[b, a])
            if (a, b) not in sg and (b, a) not in sg: return None, 'no minima'
    return sorted(range(n), key=lambda a: sum((b, a) in sg for b in range(n))), None

def bruto(T, sal):
    n, m = len(T), len(T[0]); r = []
    for P in permutations(range(n)):
        pos = {a: i for i, a in enumerate(P)}
        if all(sal[P[i]] <= sal[P[i + 1]] for i in range(n - 1)) and \
           all(pos[T[P[i]][u]] <= pos[T[P[i + 1]][u]] for u in range(m) for i in range(n - 1)): r.append(list(P))
    return r

def caso3():
    rnd = random.Random(0)
    def todas(n):
        for t in product(range(n), repeat=2 * n):
            for s in product((0, 1), repeat=n): yield [t[2 * i:2 * i + 2] for i in range(n)], s
    def azar(n, N):
        for _ in range(N): yield [[rnd.randrange(n) for _ in 'ab'] for _ in range(n)], [rnd.randrange(2) for _ in range(n)]
    for n, G in ((2, todas(2)), (3, todas(3)), (4, azar(4, 30000)), (5, azar(5, 6000))):
        mi = si = mal = 0
        for T, s in G:
            o, w = orden(T, s)
            if w == 'no minima': continue
            mi += 1; si += o is not None; B = bruto(T, s)
            mal += B != ([o] if o is not None else [])
        print('n', n, 'minimas', mi, 'con magnitud', si, 'fallos', mal)
    for p in (2, 3, 5, 8): print('contador modulo', p, orden([[(i + 1) % p, i] for i in range(p)], [int(i == p - 1) for i in range(p)]))

def caso4():
    rnd = random.Random(1); N = 200000
    for lam, c in ((2 / 3, 1.3), (0.9, 5.0)):
        H = 1 / (1 - lam)
        for M in (16, 64, 256, 1024):
            d = H / M; e = d / 2 / (1 - lam); x = 1.; k = round(x / d); x = k * d
            mal = duda = cal = 0
            for _ in range(N):
                u = rnd.random() < .5
                x = lam * x + u; k = round((lam * k * d + u) / d)
                f = (k * d >= c) != (x >= c); g = abs(k * d - c) <= e
                mal += f; duda += g; cal += f and not g
            print('lam %.3f celdas %5d: redondeo a secas falla %.4f | con aviso: calla %.4f, falla %d' % (lam, M, mal / N, duda / N, cal))

def caso5():
    """Con el orden conocido, cuantas transiciones no vistas quedan forzadas o acotadas."""
    rnd = random.Random(2)
    for c in (F(5, 11), F(17, 29), F(60, 101)):
        C = cortes(F(1, 2), c); T, sal = compila(F(1, 2), C, c); n = len(T)
        o, w = orden(T, sal); assert o == list(range(n))
        for fr in (.25, .5):
            forz = an = tot = 0
            for _ in range(200):
                for u in (0, 1):
                    v = {i: T[i][u] for i in range(n) if rnd.random() < fr}
                    for i in range(n):
                        if i in v: continue
                        a = max([v[j] for j in v if j < i], default=0); b = min([v[j] for j in v if j > i], default=n - 1)
                        assert a <= T[i][u] <= b
                        tot += 1; forz += a == b; an += b - a + 1
            print('c', c, 'estados', n, 'visto', fr, 'forzadas %.3f' % (forz / tot), 'opciones medias %.2f' % (an / tot), 'de', n)
{'1': caso1, '2': caso2, '3': caso3, '4': caso4, '5': caso5}[sys.argv[1]]()
