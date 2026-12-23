"""Problema 07. Lo que se enchufa: un generador que mezcla el lenguaje viejo con el que usa piezas, con recargo maximo garantizado."""
def con_peaje(viejos, nuevos, eps=.1, muertos=frozenset()):
    """viejos: iterador del lenguaje de siempre, en su orden. nuevos: programas que usan alguna pieza.
    muertos: puestos (desde 1) de viejos equivalentes a uno anterior EN TODO UNIVERSO; no se evaluan y su hueco es gratis.
    Garantia: el viejo de puesto t sale como muy tarde en la evaluacion t + int(eps*t)."""
    V, N = enumerate(viejos, 1), iter(nuevos); reloj = 0; fin = object(); hay = True
    sig = lambda: next(((t, p) for t, p in V if t not in muertos), None)
    v = sig()
    while v or hay:
        reloj += 1
        if hay and (v is None or v[0] + int(eps * v[0] + 1e-9) > reloj):
            p = next(N, fin)
            if p is not fin: yield p; continue
            hay = False
            if v is None: return
        yield v[1]; v = sig()
if __name__ == '__main__':
    import random
    r = random.Random(1); malos = peor = 0
    for _ in range(3000):
        n, m, e = r.randint(1, 60), r.randint(0, 80), r.choice([0, .05, .1, .3, 1, 2.5]); mu = {t for t in range(2, n + 1) if r.random() < r.choice([0, .3, .8])}
        s = list(con_peaje(range(1, n + 1), (-j for j in range(1, m + 1)), e, mu)); pos = {p: i + 1 for i, p in enumerate(s)}
        malos += sorted(s) != sorted([t for t in range(1, n + 1) if t not in mu] + [-j for j in range(1, m + 1)]) or any(pos[t] > t + int(e * t + 1e-9) for t in pos if t > 0)
        d = [t + int(e * t + 1e-9) for t in range(1, n + 1) if t not in mu]                                   # y ningun nuevo sale mas tarde que en el hueco optimo
        h = [x for x in range(1, n * 5 + m + 5) if x not in d]; malos += any(pos[-j] != h[j - 1] for j in range(1, m + 1))
    print('3000 mezclas al azar; garantia u optimalidad rotas:', malos)
