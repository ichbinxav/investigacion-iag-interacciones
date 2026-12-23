"""PHI-11..20: '34,11 % menos longitud, 104,38 % mas expansiones'. Con parada al
encontrar el objetivo, mod 31, promedio exacto sobre los 930 objetivos y muestra."""
from collections import deque
import random
def comp(g, f, p): return (g[0]*f[0] % p, (g[0]*f[1]+g[1]) % p)
PRIM = [(1, 1), (2, 0), (3, 0)]; MAC = [(9, 0), (4, 0), (2, 2)]
def bfs(ops, p):
    d = {(1, 0): 0}; q = deque([(1, 0)]); gen = {(1, 0): 0}; pop = {(1, 0): 1}; e = 0; k = 0
    while q:
        s = q.popleft(); k += 1; pop[s] = k
        for g in ops:
            e += 1; t = comp(g, s, p)
            if t not in d: d[t] = d[s]+1; gen[t] = e; q.append(t)
    return d, gen, pop
p = 31
d3, g3, k3 = bfs(PRIM, p); d6, g6, k6 = bfs(PRIM+MAC, p)
n = len(d3); S = lambda d: sum(d.values())
print('exacto sobre los 930: longitud', 1-S(d6)/S(d3), ' generaciones hasta hallar', S(g6)/S(g3)-1, ' nodos sacados', S(k6)/S(k3)-1)
print('medias', S(d3)/n, S(d6)/n, 'gen', S(g3)/n, S(g6)/n)
r = random.Random(0); keys = list(d3); L = []; E = []
for N in (50, 100, 200):
    L = []; E = []
    for _ in range(4000):
        m = [r.choice(keys) for _ in range(N)]
        L.append(1-sum(d6[x] for x in m)/sum(d3[x] for x in m)); E.append(sum(g6[x] for x in m)/sum(g3[x] for x in m)-1)
    L.sort(); E.sort(); q = lambda v: (round(100*v[100], 2), round(100*v[2000], 2), round(100*v[3900], 2))
    print('N', N, 'ahorro longitud 2,5/50/97,5 %:', q(L), ' expansiones de mas:', q(E))
# Rival sin busqueda: plegar el programa a ax+b => 1 multiplicacion + 1 suma
c = sum((a != 1)+(b != 0) for a, b in keys)/n
print('forma cerrada ax+b: instrucciones medias', c, 'para 200 problemas', 200*c)
