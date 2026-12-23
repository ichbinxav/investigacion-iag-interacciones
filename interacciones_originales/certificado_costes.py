"""Certificado retrospectivo con coste por longitud no decreciente.

No es una política de descubrimiento: recibe el vector completo para calcular la cota.
"""
from itertools import product
from math import ceil


def minimo(bits, ancho, coste):
    """Exacto si aislar un positivo cuesta al menos su consulta unitaria.

    Requiere coste(i,i+1) <= coste(a,b) cuando [a,b) contiene i.
    """
    n = len(bits)
    assert ancho >= 1 and all(b in (0, 1) for b in bits)
    total, consultas = 0, []
    for i, b in enumerate(bits):
        if b:
            total += coste(i, i + 1)
            consultas.append((i, i + 1))
    i = 0
    while i < n:
        if bits[i]:
            i += 1
            continue
        j = i
        while j < n and bits[j] == 0:
            j += 1
        # dp[t] cubre [i,t); el último intervalo [a,t) puede solaparse
        # con la cobertura anterior hasta a. Costes no negativos.
        dp = {i: (0, [])}
        for t in range(i + 1, j + 1):
            dp[t] = min(
                ((dp[a][0] + coste(a, t), dp[a][1] + [(a, t)])
                 for a in range(max(i, t - ancho), t)),
                key=lambda v: v[0],
            )
        total += dp[j][0]
        consultas += dp[j][1]
        i = j
    return total, consultas


def fuerza_bruta(bits, ancho, coste):
    """Oráculo independiente por enumeración de subconjuntos, solo para n pequeño."""
    n = len(bits)
    opciones = [(i, j) for i in range(n) for j in range(i + 1, min(n, i + ancho) + 1)]
    best = float('inf')
    for elegir in product((0, 1), repeat=len(opciones)):
        c = sum(coste(*v) for v, activo in zip(opciones, elegir) if activo)
        if c >= best:
            continue
        elegido = [v for v, activo in zip(opciones, elegir) if activo]
        if all(any((a <= i < b and (bits[i] if bits[i] else not any(bits[a:b])))
                   for a, b in elegido) for i in range(n)):
            best = c
    return best


if __name__ == '__main__':
    casos = 0
    for n in range(1, 7):
        for w in range(1, min(n, 3) + 1):
            for bits in product((0, 1), repeat=n):
                def c(a, b):
                    return b - a
                got, _ = minimo(bits, w, c)
                assert got == fuerza_bruta(bits, w, c), (n, w, bits, got)
                unit, _ = minimo(bits, w, lambda a, b: 1)
                esperado = sum(bits)
                r = 0
                for bit in (*bits, 1):
                    if bit:
                        esperado += ceil(r / w)
                        r = 0
                    else:
                        r += 1
                assert unit == esperado
                casos += 1
    print(f'OK: {casos} vectores/ancho, oráculo exhaustivo y fórmula unitaria')
