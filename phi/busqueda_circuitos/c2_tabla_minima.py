"""PHI-99..107. La distancia proyectada a dos columnas = filas distintas + (0 o 1).
¿Depende ese 0/1 solo de (fila 0, fila 1, que valores aparecen en las demas)? Si es asi,
una tabla de <=128 casos calculada en 5 bits sustituye a las de 6, 7 y 8 bits (38,48 s)."""
import sys
from time import perf_counter as T, process_time as C
sys.path.insert(0, sys.argv[1])
from b6_cotas_lib import proy
def clave(v):
    m = 0
    for x in v[2:]: m |= 1 << x
    return v[0], v[1], m >> 1            # bits: aparece 1, 2, 3
def filas(v): return (v[0] != 1)+(v[1] != 2)+sum(x != 0 for x in v[2:])
def aprende(n):
    d, e = proy(n); t = {}
    for v, k in d.items():
        x = k-filas(v); c = clave(v)
        assert t.setdefault(c, x) == x, ('no es funcion', n, v)
    return t, len(d), e
c0 = C(); mini, s, e = aprende(5); c1 = C()
print(f'tabla minima: {len(mini)} casos, de {s} estados y {e} transiciones en 5 bits, {1000*(c1-c0):.1f} ms de CPU; con exceso 1: {sum(mini.values())}')
for n in (4, 6, 7, 8):
    c0 = C(); d, e = proy(n); c1 = C(); mal = falta = 0
    for v, k in d.items():
        c = clave(v)
        if c not in mini: falta += 1
        elif filas(v)+mini[c] != k: mal += 1
    print(f'{n} bits: {len(d)} estados proyectados, errores {mal}, casos sin cubrir {falta}; construir la tabla grande de UNA pareja: {c1-c0:.2f} s de CPU y {e} transiciones', flush=True)
