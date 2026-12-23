"""Pieza para el nucleo: la memoria sobrante se convierte en UN entero de como mucho B bits; luego da candidatos por orden."""
from math import comb
def olvida(piezas, L, B):
    "piezas = numeros de L bits (posicion en el orden del lenguaje). Devuelve (n, m, entero) con entero < 2^B"
    n = len(piezas); m = max((m for m in range(L + 1) if comb(2 ** m + n - 1, n) <= 2 ** B), default=0)
    return n, m, sum(comb((p >> (L - m)) + i, i + 1) for i, p in enumerate(sorted(piezas)))
def recupera(cic, L):
    "candidatos que quedan: contienen seguro a todas las piezas olvidadas"
    n, m, z = cic; P = set()
    for i in range(n, 0, -1):
        a, b = 0, 2 ** m + n
        while b - a > 1: c = (a + b) // 2; a, b = (c, b) if comb(c, i) <= z else (a, c)
        z -= comb(a, i); P.add(a - i + 1)
    for p in sorted(P): yield from range(p << (L - m), (p + 1) << (L - m))
if __name__ == '__main__':
    import random, itertools as it
    r = random.Random(0); mal = 0
    for _ in range(300):
        L = r.randint(2, 14); n = r.randint(1, min(20, 2 ** L)); X = r.sample(range(2 ** L), n); B = r.randint(0, n * L); c = olvida(X, L, B); S = list(recupera(c, L)); mal += not (set(X) <= set(S) and c[2] < 2 ** B and len(S) <= n << (L - c[1]))
    for n in (1, 2, 3):
        for X in it.combinations(range(16), n):
            for B in range(4 * n + 1): c = olvida(X, 4, B); mal += not (set(X) <= set(recupera(c, 4)) and c[2] < 2 ** B)
    X = r.sample(range(2 ** 18), 64); c = olvida(X, 18, 576); S = list(recupera(c, 18)); print('fallos', mal, '| 64 piezas de 18 bits en', c[2].bit_length(), 'bits; candidatos', len(S), 'de', 2 ** 18, '; estan todas:', set(X) <= set(S))
