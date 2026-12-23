"""Diseno de auditorias: centinelas espaciados + rafaga de confirmacion. Cotas exactas con binomiales, sin simular."""
import math
import numpy as np
from scipy.stats import binom

def kl(a, b):
    f = lambda x, y: 0.0 if x == 0 else x * math.log(x / y)
    return f(a, b) + f(1 - a, 1 - b)

def suelo(theta, rho, r, D, beta, a):
    """(auditorias por caso inevitables antes del cambio; las que necesita cualquier ritmo constante)."""
    return kl(a, 1 - beta) / kl(theta, rho) / D, kl(1 - beta, a) / kl(rho, r) / D

def minimo_k(n, r, tope):
    """Menor k con P(Bin(n,r) >= k) <= tope."""
    return int(binom.isf(tope, n, r)) + 1

def ritmo_unico(theta, rho, r, D, beta, N, alfa):
    """Un caso auditado por bloque de m; avisa si hay k fallos en los ultimos n auditados."""
    for m in range(D // 2, 0, -1):
        n = (D + 1) // m - 1
        if n < 1: continue
        lo = 1
        while (N / m) * r * binom.sf(lo - 2, n - 1, r) > alfa: lo += 1
        if binom.sf(lo - 1, n, rho) >= 1 - beta: return dict(m=m, n=n, k=lo, coste=1 / m)

def dos_ritmos(theta, rho, r, D, beta, N, alfa, y0=None, y1=None, c=1.0, C=1.0, prudente=False):
    """Centinela (senal con tasas y0 antes, y1 despues, precio c) y rafaga de n2 auditorias completas (precio C).
    prudente: la cota de falsas alarmas no usa que el disparo sea raro (obligado si la senal no es el fallo)."""
    y0 = theta if y0 is None else y0; y1 = rho if y1 is None else y1; mejor = None
    n2s = np.unique(np.round(np.geomspace(20, D * .9, 45)).astype(int))
    for m in np.unique(np.round(np.geomspace(1, D / 2, 70)).astype(int)):
        if mejor and c / m >= mejor['coste']: continue
        n2 = n2s[(D + 1 - n2s) // m - 1 >= 1]; n1 = (D + 1 - n2) // m - 1
        for k1 in range(1, 60):
            p1 = binom.sf(k1 - 1, n1, y1); v = p1 >= 1 - beta
            if not v.any(): break
            disp = 1.0 if prudente else r * binom.sf(k1 - 2, n1 - 1, r)
            k2 = binom.isf(np.minimum(alfa * m / (N * disp), 1 - 1e-12), n2, r) + 1
            pot = p1 * binom.sf(k2 - 1, n2, rho); v = v & (pot >= 1 - beta)
            if not v.any(): continue
            co = (c + C * n2 * y0 * binom.sf(k1 - 2, n1 - 1, y0)) / m; co = np.where(v, co, np.inf); i = int(co.argmin())
            if mejor is None or co[i] < mejor['coste']:
                mejor = dict(m=int(m), n1=int(n1[i]), k1=k1, n2=int(n2[i]), k2=int(k2[i]), coste=float(co[i]), potencia=float(pot[i]))
    return mejor
