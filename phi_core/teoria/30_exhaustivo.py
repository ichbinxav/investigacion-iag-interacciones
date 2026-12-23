"""Comprueba los teoremas 1-4 de 30.md en maquinas pequenas. d[s][a] = estado siguiente; inicio 0; todo estado alcanzable."""
import itertools, random, sys
from math import gcd, prod
def alcanza(d, B, s=0):
    v, p = {s}, [s]
    while p:
        x = p.pop()
        for a in B:
            y = d[x][a]
            if y not in v: v.add(y); p.append(y)
    return v
def borra(d, B, k):
    """borrar las letras fuera de B, esta bien definido sobre estados?"""
    r, p = {0: 0}, [0]
    while p:
        x = p.pop()
        for a in range(k):
            y = d[x][a]; z = d[r[x]][a] if a in B else r[x]
            if y not in r: r[y] = z; p.append(y)
            elif r[y] != z: return False
    return True
def conmutan(d, a, b): return all(d[d[s][a]][b] == d[d[s][b]][a] for s in range(len(d)))
def conm(d, P): return all(conmutan(d, a, b) for B, C in itertools.combinations(P, 2) for a in B for b in C)
def parte(d, P, k): return conm(d, P) and all(borra(d, B, k) for B in P)
def cuenta(d, P): return conm(d, P) and prod(len(alcanza(d, B)) for B in P) == len(d)
def particiones(l):
    if not l: yield []; return
    x, r = l[0], l[1:]
    for P in particiones(r):
        yield [[x]] + P
        for i in range(len(P)): yield P[:i] + [[x] + P[i]] + P[i+1:]
def periodo(d, k):
    """mayor m tal que 'longitud mod m' es funcion del estado (0 = sin limite); arbol + aristas"""
    n, p, g = {0: 0}, [0], 0
    while p:
        x = p.pop()
        for a in range(k):
            y = d[x][a]
            if y not in n: n[y] = n[x] + 1; p.append(y)
            else: g = gcd(g, n[x] + 1 - n[y])
    return g
def revisa(d, k, C):
    n = len(d)
    if len(alcanza(d, range(k))) < n: return
    C['maquinas'] += 1
    Ps = [sorted(map(sorted, P)) for P in particiones(list(range(k)))]
    si = []
    for P in Ps:
        x = parte(d, P, k)
        if x != cuenta(d, P): C['FALLO_recuento'] += 1
        if x: si.append(P)
    if len(si) > 1: C['partibles'] += 1
    for P, Q in itertools.combinations(si, 2):
        C['encuentros'] += 1
        M = sorted(sorted(set(B) & set(D)) for B in P for D in Q if set(B) & set(D))
        if M not in si: C['FALLO_encuentro'] += 1
    if all(len({d[s][a] for s in range(n)}) == n for a in range(k)):
        for P in Ps:
            if len(P) == 2 and conm(d, P):
                A, B = alcanza(d, P[0]), alcanza(d, P[1]); C['reversibles'] += 1
                if len(A & B) > 1: C['con_reloj_comun'] += 1
                if n * len(A & B) != len(A) * len(B): C['FALLO_comun'] += 1
def main():
    from collections import Counter
    for n, k in ((2, 2), (3, 2), (4, 2), (2, 3), (3, 3)):
        C = Counter()
        for f in itertools.product(itertools.product(range(n), repeat=k), repeat=n): revisa(f, k, C)
        print('exhaustivo n=%d letras=%d' % (n, k), dict(C), flush=True)
    C = Counter(); S = list(itertools.permutations(range(4)))
    for t in itertools.product(S, repeat=3): revisa(tuple(zip(*t)), 3, C)
    print('permutaciones n=4 letras=3', dict(C), flush=True)
    # dia comun m + reloj propio n: a=(1,1), b=(0,1)
    mal = 0; solap = 0
    for n in range(2, 13):
        for m in range(2, 13):
            d = [(((i+1) % n)*m + (j+1) % m, i*m + (j+1) % m) for i in range(n) for j in range(m)]
            I = alcanza(d, [0]) & alcanza(d, [1])
            mal += periodo(d, 2) != m or len(I) != m // gcd(n, m); solap += len(I) != m
    print('dia comun: fallos', mal, 'casos en que la interseccion no da el dia entero', solap, 'de 121')
if __name__ == '__main__': main()
