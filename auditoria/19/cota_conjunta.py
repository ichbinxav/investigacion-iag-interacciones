"""Cota de certificacion de LX (cap.py) con redondeo conjunto. Solo biblioteca estandar.

cap.py redondea cada una de las b altas al centro de su celda: el error de una
suma parcial es <=20b/g con g niveles por signo. Base_redondeo.md ya demuestra
que, eligiendo a la vez hacia donde sube cada una, el peor error de cualquier
suma parcial con paso H y recorte e es, con t coordenadas recortadas y n=b-t,
   max(a, c, ((n+1-r)a + r c + r(n+1-r)H)/(n+1)),  a+c<=t e.
Aqui se usa ese radio. Lo demas de la prueba (submuestreo de filas buenas,
pivotes de volumen maximo, anticadenas, suma sobre soportes) no cambia.
Todo en fracciones exactas.
"""
from math import comb as C
from fractions import Fraction as F
from functools import lru_cache

def radio_rejilla(b, e, H):
    peor = F(0)
    for t in range(b + 1):
        n = b - t
        # la expresion es lineal en a con a+c<=te: bastan los extremos
        for a, c in ((t * e, F(0)), (F(0), t * e)):
            peor = max(peor, a, c)
            for r in range(1, n + 1):
                peor = max(peor, ((n + 1 - r) * a + r * c + r * (n + 1 - r) * H) / (n + 1))
    return peor

@lru_cache(None)
def radio(b, L):
    """Radio con L niveles por signo en [80,120], recorte e igualando b e = H D(b)."""
    if b == 0: return F(0)
    if L == 1: return F(20 * b)
    D = F((b + 1) ** 2 // 4, b + 1)
    e = 40 * D / (b * (L - 1) + 2 * D)
    H = (40 - 2 * e) / (L - 1)
    return radio_rejilla(b, e, H)

def niveles_original(b, r):
    return 1 + (20 * b * (r + 1)) // (40 - 2 * (r + 1))

@lru_cache(None)
def niveles_conjunto(b, r):
    """Menor L con 2(r+1)(2+radio)<80."""
    if b == 0: return 1
    tope = F(40, r + 1) - 2
    L = 1
    while not radio(b, L) < tope: L += 1
    return min(L, niveles_original(b, r))   # nunca peor que el original

def _termino(m, h, r, niv, b):
    p = F(C(h, h // 2), 2 ** h)
    l = min(m - r, 8 * p.denominator // (p.denominator - p.numerator))
    return (2 * niv) ** b * p ** (m - l - r) / C(l, 8)

def riesgo(m, s, K, niveles):
    out = F(0)
    for t in range(s + 1):
        for w in range(K + 1 - s + t):
            if not t + w: continue
            v = min(_termino(m, t + b, s - t + w - b, niveles(b, s - t + w - b), b)
                    for b in range(int(t == 0), w + 1))
            out += C(m, 8) * C(s, t) * C(256 - s, w) * v
    return out

def peor(m, K, niveles):
    return max((riesgo(m, s, K, niveles), s) for s in range(16))
