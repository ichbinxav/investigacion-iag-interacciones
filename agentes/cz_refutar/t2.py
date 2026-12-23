"""2: perezoso que elige trayectoria. Evaluador del autor (holdout.worlds.build) solo como caja negra; todo lo demas propio.
Tarifa del autor: 128 estados iniciales + 1 por lectura + 16 por imposicion. Uso: t2.py RUTA semilla n salida"""
import sys,random,json
import numpy as np
sys.path.insert(0,sys.argv[1])
from holdout.worlds import build
from itertools import combinations
s0,n,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
I=[];J=[];O=[];Dl=[]
for o,ps in ((0,[(i,i) for i in range(16)]),(1,list(combinations(range(16),2))),(2,list(combinations(range(16),2))),(3,list(combinations(range(16),2)))):
    for i,j in ps:
        for d in range(-3,4):I.append(i);J.append(j);O.append(o);Dl.append(d)
I,J,O,Dl=map(np.array,(I,J,O,Dl));H=len(I);assert H==2632
def resp(x):
    x=np.asarray(x);u,v=x[I],x[J];return np.clip(np.select([O==0,O==1,O==2],[u,np.minimum(u,v),np.maximum(u,v)],np.abs(u-v))+Dl,0,127)
P2=[[2,7,23,39,52,61,66,68,75,82,83,96,111,113,120,125],[124,120,117,113,110,107,104,88,68,61,43,39,35,29,25,10]]
def paso(V,r,y):
    """lee las salidas dudosas; devuelve numero de lecturas"""
    k=0
    for j in range(16):
        if len(V[j])>1:
            g=r[V[j]]
            if (g!=g[0]).any():k+=1;V[j]=V[j][g==y[j]]
    return k
def valor(V,r):
    """informacion esperada (bits) menos lambda por lectura, y numero de lecturas"""
    bits=0;lec=0
    for v in V:
        if len(v)>1:
            c=np.bincount(r[v]);c=c[c>0]
            if len(c)>1:lec+=1;m=len(v);bits+=np.log2(m)-(c*np.log2(c)).sum()/m
    return bits,lec
def juega(tick,X0,regla,T=8,imp=None):
    V=[np.arange(H)]*16;lec=0;impu=0
    if imp:
        for x in imp:
            r=resp(x);impu+=16;lec+=paso(V,r,tick(list(x)))
    cur=[list(x) for x in X0];t=[0]*len(cur);cache=[resp(x) for x in cur]
    while True:
        A=[c for c in range(len(cur)) if t[c]<T]
        if not A:break
        if all(len(v)==1 for v in V):break
        c=regla(V,cache,A,t)
        y=tick(cur[c]);lec+=paso(V,cache[c],y);cur[c]=y;t[c]+=1;cache[c]=resp(y)
    return lec,impu,V
orden=lambda V,ca,A,t:A[0]
def anchura(V,ca,A,t):return min(A,key=lambda c:(t[c],c))
def elige(V,ca,A,t):
    z=[(valor(V,ca[c]),c) for c in A];cero=[c for (b,l),c in z if l==0]
    if cero:return cero[0]          # paso gratis: avanza y abre un estado nuevo
    return max(z,key=lambda q:(q[0][0]/q[0][1],-q[1]))[1]
def elige_total(V,ca,A,t):
    z=[(valor(V,ca[c]),c) for c in A];cero=[c for (b,l),c in z if l==0]
    if cero:return cero[0]
    return max(z,key=lambda q:(q[0][0],-q[1]))[1]
rows=[]
for s in range(s0,s0+n):
    tick,meta=build(s);rng=random.Random(s+810000);X=[[rng.randrange(128) for _ in range(16)] for _ in range(8)]
    names=('copy','min','max','gap');ver=[(names.index(o),i,(i if j<0 else j),d) for o,i,j,d in meta['rules']]
    f={}
    for nm,rg,imp in (('perezoso en orden',orden,None),('perezoso por anchura',anchura,None),('elige por bits/lectura',elige,None),('elige por bits',elige_total,None),('plan2',orden,P2),('1 estimulo + elige',elige,P2[:1])):
        l,i,V=juega(tick,X,rg,imp=imp);assert all(any((O[k],I[k],J[k],Dl[k])==ver[j] for k in V[j]) for j in range(16))
        f[nm]=128+l+i
    rows.append(f)
json.dump(rows,open(out,'w'));g=np.random.default_rng(8800002)
M=list(rows[0]);C={m:np.array([r[m] for r in rows],float) for m in M};ix=g.integers(0,n,(5000,n))
for m in M:
    c=C[m];a=[ (c-C[b])[ix].mean(1) for b in ('perezoso en orden','plan2')]
    print(f"{m:24s} coste {c.mean():7.2f} ahorro {100*(1-c.mean()/1152):.2f} % | menos perezoso [{np.quantile(a[0],.025):.2f};{np.quantile(a[0],.975):.2f}] | menos plan2 [{np.quantile(a[1],.025):.2f};{np.quantile(a[1],.975):.2f}] gana/empata/pierde al perezoso {(c<C['perezoso en orden']).sum()}/{(c==C['perezoso en orden']).sum()}/{(c>C['perezoso en orden']).sum()}")
