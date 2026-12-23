"""Comprobacion exhaustiva en pequeno de los lemas 1 y 2 de 46.md."""
from itertools import product, combinations
from math import comb
def usa(p,g):
    d={}
    return all(d.setdefault(a,b)==b for a,b in zip(p,g))
def part(v):
    d={}; return tuple(d.setdefault(a,len(d)) for a in v)
# Lema 1: todas las casillas posibles (todo conjunto no vacio de mundos), 3 puntos, k=3
m,k=3,3; P=list(product(range(k),repeat=m)); G=list(product((0,1),repeat=m)); n=mal=0
for bits in range(1,1<<len(G)):
    B=[g for i,g in enumerate(G) if bits>>i&1]; R=part(tuple(zip(*B))); r=max(R)+1
    n+=1; mal+= len(B)>2**r or [p for p in P if all(usa(p,g) for g in B)]!=[p for p in P if usa(p,R)]
print('lema1 conjuntos',n,'fallos',mal)
# Lema 2: fraccion de parejas (p,h) de un mundo que cubre una casilla con r>=3 clases
def cuenta(tams,c):   # aplicaciones de los puntos a c colores sin compartir color entre clases
    tot=0
    for asg in product(range(-1,len(tams)),repeat=c):   # -1: color sin usar
        q=[asg.count(i) for i in range(len(tams))]
        if min(q)==0: continue
        w=1
        for t,x in zip(tams,q): w*=sum((-1)**i*comb(x,i)*(x-i)**t for i in range(x+1))  # sobreyectivas
        tot+=w
    return tot
def comp(n,a,mi=1):
    if a==1:
        if n>=mi: yield (n,)
        return
    for x in range(mi,n//a+1):
        for r in comp(n-x,a-1,x): yield (x,)+r
n=mal=0; peor=0
for k in (4,6):
    c=k//2
    for m1 in range(1,13):
        for a in range(1,c+1):
            for t in comp(m1,a):
                f=cuenta(t,c)/c**m1; cota=a**c*(1-(a-1)/c)**m1; n+=1; mal+= f>cota+1e-12; peor=max(peor,f/cota)
print('lema2 casos',n,'fallos',mal,'mayor fraccion/cota',round(peor,3))
