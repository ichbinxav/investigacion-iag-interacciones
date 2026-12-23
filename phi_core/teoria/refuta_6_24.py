"""Refuta 24: T3 dice que decidir todos los COMPUESTOS (A y B movidos) cuesta >= 2v^k-1. Minimo real, por uniones-busqueda (zigzag) y tambien por leyes."""
import itertools as it, time
def pares(m,v,k):
    P=list(it.product(range(v),repeat=m)); Rs=list(it.combinations(range(m),k)); return P,Rs
def leyes(m,v,k):
    P,Rs=pares(m,v,k); F=set()
    for R in Rs:
        cel=list(it.product(range(v),repeat=k))
        for t in it.product((0,1),repeat=len(cel)): g=dict(zip(cel,t)); F.add(tuple(g[tuple(p[i] for i in R)] for p in P))
    return P,F
def minimo(m,v,k,A,solo):
    P,F=leyes(m,v,k); F=list(F); B=[i for i in range(m) if i not in A]
    obj=[j for j,p in enumerate(P) if not solo or (any(p[i] for i in A) and any(p[i] for i in B))]
    L=[sum(f[j]<<j for j in range(len(P))) for f in F]; ob=sum(1<<j for j in obj)
    dif={a^b for a,b in it.combinations(L,2)}; dif=[d for d in dif if d&ob]     # C sirve si toca toda diferencia que afecte a un compuesto
    dif=[d for d in dif]; t=time.time()
    for q in range(1,len(P)+1):
        for C in it.combinations(range(len(P)),q):
            c=sum(1<<j for j in C)
            if all(c&d for d in dif): return q,[P[j] for j in C]
for m,v,k,A in ((2,2,1,[0]),(2,3,1,[0]),(2,4,1,[0]),(3,2,1,[0]),(4,2,1,[0,1]),(4,2,2,[0,1])):
    print('m,v,k',m,v,k,'cota',2*v**k-1,'| solo compuestos:',minimo(m,v,k,A,True),'| todos los puntos:',minimo(m,v,k,A,False)[0],flush=True)
