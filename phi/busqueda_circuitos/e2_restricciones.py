"""PHI-22..26. 'Sistema binario compatible de rango r: 2^(n-r) soluciones'. Comprobacion por
fuerza bruta y comparacion con resolver por eliminacion. Tambien el caso incompatible."""
import random
from time import process_time as C
def elimina(F, n):
    """F: filas (mascara | b<<n). Devuelve (compatible, rango, solucion, base del nucleo)"""
    piv = {}
    for f in F:
        for c, g in piv.items():
            if f >> c & 1: f ^= g
        if f & ((1 << n)-1):
            c = (f & ((1 << n)-1)).bit_length()-1
            for k in piv:
                if piv[k] >> c & 1: piv[k] ^= f
            piv[c] = f
        elif f: return False, len(piv), None, None
    x = sum(((g >> n) & 1) << c for c, g in piv.items()); nuc = []
    for l in range(n):
        if l not in piv: nuc.append((1 << l) | sum(1 << c for c, g in piv.items() if g >> l & 1))
    return True, len(piv), x, nuc
r = random.Random(22); n = 12; comp = inc = mal = 0; tb = tg = 0
for _ in range(300):
    F = [r.getrandbits(n+1) for _ in range(r.randint(1, 14))]
    if r.random() < .3 and len(F) > 1: F.append(F[0] ^ F[1])
    t = C(); S = {x for x in range(1 << n) if all(((x & f).bit_count() & 1) == f >> n & 1 for f in F)}; tb += C()-t
    t = C(); ok, k, x0, N = elimina(F, n); tg += C()-t
    if not ok: inc += 1; mal += bool(S); continue
    G = {x0}
    for v in N: G |= {g ^ v for g in G}
    comp += 1; mal += len(S) != 2**(n-k) or G != S
print(f'n={n}: compatibles {comp}, incompatibles {inc} (0 soluciones, no 2^(n-r)), fallos {mal}; fuerza bruta {1e6*tb/300:.0f} us por sistema, eliminacion {1e6*tg/300:.0f} us')
