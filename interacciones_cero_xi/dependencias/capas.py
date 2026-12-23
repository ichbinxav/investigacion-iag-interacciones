"""Restricciones binarias arbitrarias en un autómata finito por capas.

Cada tabla es una tupla de filas (destino_0, destino_1). -1 prohíbe un arco.
La función read(i) es la única entrada en tiempo de consulta.
"""
from functools import lru_cache


@lru_cache(maxsize=4096)
def antes(tabla, despues):
    return sum(1 << i for i, fila in enumerate(tabla)
               if any(j >= 0 and despues >> j & 1 for j in fila))


def preparar(tablas, finales, inicio=0):
    """Máscara de estados desde los que existe algún sufijo aceptado."""
    ok = [0] * (len(tablas) + 1)
    ok[-1] = sum(1 << j for j in set(finales))
    for i in reversed(range(len(tablas))):
        ok[i] = antes(tablas[i], ok[i+1])
    if not ok[0] >> inicio & 1:
        raise ValueError('Soporte vacío')
    return ok


@lru_cache(maxsize=32768)
def pasos(tabla, viable, p, rivales):
    """Arcos (bit real, destino real, nueva máscara, coste en línea, coste certificado)."""
    dest = [0, 0]
    while rivales:
        b = rivales & -rivales
        rivales -= b
        for bit, j in enumerate(tabla[b.bit_length()-1]):
            if j >= 0:
                dest[bit] |= 1 << j
    fila = tabla[p]
    posibles = [j >= 0 and viable >> j & 1 for j in fila]
    precio = int(all(posibles))
    arcos = []
    for bit, j in enumerate(fila):
        if not posibles[bit]:
            continue
        r = dest[bit] & viable
        # Un rival que ya comparte estado siempre puede copiar el resto.
        if r >> j & 1:
            continue
        oculto = r | (dest[1-bit] & viable)
        if posibles[1-bit]:
            oculto |= 1 << fila[1-bit]
        if not (oculto >> j & 1):
            arcos.append((bit, j, oculto, precio, 0))
        if r != oculto:
            arcos.append((bit, j, r, precio, 1))
    return arcos


def ejecutar(tablas, ok, read, inicio=0):
    """Identifica toda la palabra al consultar solo si ambos bits siguen viables."""
    p, coste = inicio, 0
    respuesta = bytearray(len(tablas))
    for i, tabla in enumerate(tablas):
        a,b = tabla[p]
        puede0 = a >= 0 and ok[i+1] >> a & 1
        puede1 = b >= 0 and ok[i+1] >> b & 1
        if puede0 and puede1:
            x = read(i)
            coste += 1
            if x not in (0, 1):
                raise ValueError('Lectura no binaria')
        else:
            x = int(puede1)
        p = tabla[p][x]
        respuesta[i] = x
    return respuesta, coste


def brecha(tablas, ok, palabra=None, inicio=0):
    """Exceso máximo de ejecutar sobre todo el soporte o exceso de una palabra."""
    if palabra is not None and len(palabra) != len(tablas):
        raise ValueError('Longitud incompatible')
    dp = {(inicio, 0): 0}
    for i, tabla in enumerate(tablas):
        nuevo = {}
        for (p, r), valor in dp.items():
            for bit, j, t, precio, certificado in pasos(tabla, ok[i+1], p, r):
                if palabra is not None and bit != palabra[i]:
                    continue
                clave = (j, t)
                candidato = valor + precio - certificado
                if clave not in nuevo or nuevo[clave] < candidato:
                    nuevo[clave] = candidato
        dp = nuevo
    if not dp:
        raise ValueError('Palabra incompatible con el soporte')
    return max(v for (p, r), v in dp.items() if not r)
