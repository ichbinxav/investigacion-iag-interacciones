"""PHI-21. Busqueda en el grupo afin modulo 1009 con x+1, 2x, 3x (los mismos
operadores de PHI-11..20; son una SUPOSICION: el documento no los da).
Esferas exactas, coste unidireccional y bidireccional por distancia."""
import numpy as np, json
p = 1009; N = p*(p-1); PRIM = [(1, 1), (2, 0), (3, 0)]
inv = lambda a: pow(a, -1, p)
def esferas(left):
    # estado a*p+b ; left=True: aplicar operador despues ; False: antes (inverso no necesario: grafo distinto, mismo grupo)
    dist = np.full(p*p, -1, np.int8); fr = np.array([1*p+0]); dist[fr] = 0; tam = [1]; k = 0
    while len(fr):
        a, b = fr//p, fr % p; k += 1
        nx = np.concatenate([(ga*a % p)*p + (ga*b+gb) % p for ga, gb in PRIM])
        nx = np.unique(nx[dist[nx] < 0]); dist[nx] = k; fr = nx
        if len(fr): tam.append(len(fr))
    return dist, tam
dist, tam = esferas(True)
print('estados', sum(tam), 'de', N, 'esferas', tam)
ac = np.cumsum(tam)
print('acumulado', ac.tolist())
print('1.396.119/3 =', 1396119/3, ' 26.058/3 =', 26058/3, ' por objetivo', 1396119/3/40, 26058/3/40)
print('media de distancia de un objetivo al azar', float((np.arange(len(tam))*tam).sum()/sum(tam)))
# Coste esperado unidireccional (evaluaciones hasta hallar, media dentro de la capa) por distancia
for d in range(1, len(tam)):
    ini = 3*ac[d-2] if d > 1 else 0; fin = 3*ac[d-1]
    print(d, 'uni: entre', int(ini), 'y', int(fin), 'evaluaciones; media', (ini+fin)/2)
