"""Problema 07. Busca contraejemplos, exhaustivamente, a los teoremas 1, 2 y 3 de 07.md."""
import itertools, sys
from fractions import Fraction as Fr
from math import comb
def alap(plazos, nb):
    "programa viejo lo mas tarde posible; huecos para los nuevos. Devuelve (posiciones viejas, huecos) o None si es imposible"
    pos = {}; libre = None
    for i in sorted(range(len(plazos)), key=lambda i: -plazos[i]):
        libre = plazos[i] if libre is None else min(plazos[i], libre - 1); pos[i] = libre
        if libre < 1: return None
    oc = set(pos.values()); h = []; x = 1
    while len(h) < nb:
        if x not in oc: h.append(x)
        x += 1
    return pos, h
def teo12():
    "todas las listas viejas (nuevo/duplicado) de largo n, todos los recargos y TODOS los ordenes posibles de viejos+nuevos"
    casos = ordenes = fallos = 0
    for n in range(1, 6):
        for dup in itertools.product([0, 1], repeat=n - 1):
            firsts = [1] + [t for t, d in zip(range(2, n + 1), dup) if not d]
            for delta in itertools.product([0, 1, 2], repeat=len(firsts)):       # recargo cualquiera, ni siquiera creciente
                d = [t + e for t, e in zip(firsts, delta)]; k = len(d)
                for nb in (1, 2, 3):
                    casos += 1; H = max(max(d), 1) + nb; items = k + nb
                    mejor = [None] * nb; todos = []                              # posicion minima de cada nuevo sobre todos los ordenes validos
                    for perm in itertools.permutations(range(items)):
                        # perm[i] = puesto (0..) del elemento i; los nuevos conservan su orden
                        if any(perm[k + j] > perm[k + j + 1] for j in range(nb - 1)): continue
                        ordenes += 1
                        if all(perm[i] + 1 <= d[i] for i in range(k)):
                            b = [perm[k + j] + 1 for j in range(nb)]; todos.append(b)
                    a = alap(d, nb)
                    # sin huecos ociosos: comprimimos el horario ALAP y comparamos con lo mejor posible
                    if (a is None) != (not todos): fallos += 1; continue
                    if a is None: continue
                    pos, h = a; mejor = [min(b[j] for b in todos) for j in range(nb)]
                    if mejor != h: fallos += 1
                    # formula: C(x) = min_{y>=x} (y - #plazos<=y)
                    C = lambda x: min(y - sum(q <= y for q in d) for y in range(x, H + 2))
                    if any(sum(z <= x for z in h) != C(x) for x in range(1, H + 1) if x <= h[-1]): fallos += 1
                    # teorema 1 (Hall): demandas tau de los nuevos
                    for tau in itertools.combinations_with_replacement(range(1, H + 1), nb):
                        hall = all(sum(q <= y for q in d) + sum(q <= y for q in tau) <= y for y in range(1, H + 1))
                        if hall != any(all(b[j] <= tau[j] for j in range(nb)) for b in todos): fallos += 1
    return casos, ordenes, fallos
cat = lambda n: comb(2 * n, n) // (n + 1)
def teo3():
    "cuentas exactas de arboles frente a enumeracion; ley de uso minimo"
    malos = 0
    for k in (1, 2, 3):
        for b in (1, 2, 3):
            T = [k]
            for n in range(1, 7): T.append(b * sum(T[i] * T[n - 1 - i] for i in range(n)))
            malos += any(T[n] != cat(n) * b ** n * k ** (n + 1) for n in range(7))
    N = lambda k, b, n: sum(cat(i) * b ** i * k ** (i + 1) for i in range(n + 1))
    tabla = []
    for k, b in ((3, 3), (5, 4), (8, 6), (20, 10)):
        for n in (4, 8, 16, 32):
            sube = N(k + 1, b, n) / N(k, b, n)
            m = max(m for m in range(-1, n + 1) if m < 0 or N(k + 1, b, m) < N(k, b, n - 1) + 1)   # con tamano <= m gana seguro
            tabla.append((k, b, n, round(sube, 2), n - m))
    return malos, tabla
if __name__ == '__main__':
    print('teoremas 1 y 2: casos %d, ordenes revisados %d, contraejemplos %d' % teo12())
    m, t = teo3(); print('cuentas de arboles que no cuadran:', m); print('k  b  n  encarece  nodos que la pieza debe ahorrar para ganar seguro')
    for r in t: print(*r)
