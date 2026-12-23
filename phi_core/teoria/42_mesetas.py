"""42. Mesetas de la busqueda de representacion. Comprueba, para TODOS los subespacios V de GF(2)^n (n<=6):
la primera bajada del numero de mandos esenciales, con recodificaciones elementales (un mando pasa a ser XOR de dos),
cuesta exactamente d-1 pasos, donde d = peso minimo de una direccion muerta apoyada en los mandos esenciales.
Uso: python 42_mesetas.py n"""
import itertools, sys, collections
def subspaces(n):
    nivel={frozenset([0])}; todos=set(nivel)
    for r in range(n):
        nuevo=set()
        for S in nivel:
            for v in range(1,2**n):
                if v not in S: nuevo.add(S|frozenset(x^v for x in S))
        todos|=nuevo; nivel=nuevo
    return todos
def op(S,i,j,n):  # nueva variable: col i += col j
    return frozenset(v ^ ((((v>>j)&1))<<i) for v in S)
def supp(S):
    m=0
    for v in S: m|=v
    return m
def dmin(S,n):
    s=supp(S); best=None
    for a in range(1,2**n):
        if a & ~s: continue
        if all(bin(a&v).count('1')%2==0 for v in S):
            w=bin(a).count('1'); best=w if best is None else min(best,w)
    return best
n=int(sys.argv[1]); U=subspaces(n); G=[(i,j) for i in range(n) for j in range(n) if i!=j]
adj={S:[op(S,i,j,n) for i,j in G] for S in U}
def bfs(src):
    D={S:0 for S in src}; Q=collections.deque(src)
    while Q:
        S=Q.popleft()
        for T in adj[S]:
            if T not in D: D[T]=D[S]+1; Q.append(T)
    return D
pc=lambda S: bin(supp(S)).count('1')
bad=0; tab=collections.Counter(); tot=collections.Counter()
for m in range(1,n+1):
    Dm=bfs([S for S in U if pc(S)<m])
    for S in U:
        if pc(S)==m and len(S)>1:
            r=len(S).bit_length()-1
            if r==m: continue
            d=dmin(S,n); x=Dm[S]
            tab[(r,m,d,x)]+=1
            if x!=d-1: bad+=1
for r in range(n+1):
    Do=bfs([S for S in U if len(S)==2**r and pc(S)==r])
    for S in U:
        if len(S)==2**r and r>0: tot[(r,pc(S),dmin(S,n) if pc(S)>r else 0,Do[S])]+=1
print('n',n,'subespacios',len(U),'contraejemplos a x=d-1:',bad)
print('(r,m,d,primera_bajada):cuantos',sorted(tab.items()))
print('(r,m,d,dist_optimo):cuantos',sorted(tot.items()))
