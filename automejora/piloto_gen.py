"""Vidas de ENSAYO con una biblioteca oculta de 6 operaciones (3 formulas de 2 operaciones y 3 tablas de 2 variables). Solo sirven para calcular tamanos:
los mundos de la prueba de verdad los escribe otro. En cada mundo, 2 de las 6 acciones usan operaciones de la biblioteca con otras variables y otro desplazamiento."""
import numpy as np
from mundo import *
OPS=[lambda x,y:(x+y)%5,lambda x,y:(x-y)%5,lambda x,y:(x*y)%5,max,min]
class Bib(Mundo):
    def __init__(s,E,eps): s.efectos,s.eps=E,eps
    def tocadas(s,a): return tuple(s.efectos[a])
    def dinamica(s,x,a,h):
        y=list(x)
        for i,l in s.efectos[a].items(): y[i]=valor(l,x) if len(l)==4 else int(l[0][tuple(x[v] for v in l[1])]+l[2])%K
        return tuple(y),h
def biblioteca(r):
    L=[]
    while len(L)<3:
        f,g=OPS[int(r.integers(5))],OPS[int(r.integers(5))]; T=np.array([[[g(f(a,b),c) for c in range(5)] for b in range(5)] for a in range(5)])
        if all((np.diff(T,axis=j)!=0).any() for j in range(3)): L.append(T)
    return L+[r.integers(0,5,(5,5)) for _ in range(3)]
def vida(v,mundos=5):
    r=np.random.default_rng([7700,v]); B=bolsa(r); L=biblioteca(r); out=[]
    for _ in range(mundos):
        E=efectos_catalogo(r,B); acc=sorted(int(x) for x in r.choice(A,2,replace=False))
        for a in acc: T=L[int(r.integers(6))]; E[a][sorted(E[a])[0]]=(T,tuple(int(x) for x in r.choice(M,T.ndim,replace=False)),int(r.integers(5)))
        out.append(dict(mundo=Bib(E,float(r.choice(RUIDOS))),tipo='biblioteca',ajena=True,acciones_ajenas=acc))
    return out
