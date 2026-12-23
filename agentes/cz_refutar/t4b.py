"""4b: se pueden escribir los 51 en H91? busca con flip, gray, prefixxor (todas de flujo) y compara maquinas en toda longitud."""
import json,sys,collections,itertools
from t4 import exacto,rows
# maquinas de Mealy: lista de estados -> (sig0,sal0,sig1,sal1)
OP={'flip':[(0,1,0,0)],'gray':[(0,0,1,1),(0,1,1,0)],'prefixxor':[(0,0,1,1),(1,1,0,0)]}
def comp(A,B):
    ids={(0,0):0};q=[(0,0)];o=[]
    for a,b in q:
        r=[]
        for x in (0,1):
            na,y=A[a][2*x],A[a][2*x+1];nb,z=B[b][2*y],B[b][2*y+1];t=(na,nb)
            if t not in ids:ids[t]=len(ids);q.append(t)
            r+=[ids[t],z]
        o.append(tuple(r))
    return o
def igual(A,B):
    v={(0,0)};q=[(0,0)]
    for a,b in q:
        for x in (0,1):
            if A[a][2*x+1]!=B[b][2*x+1]:return False
            t=(A[a][2*x],B[b][2*x])
            if t not in v:v.add(t);q.append(t)
    return True
prog=[((),[(0,0,0,1)])];dist=[prog[0]];
for k in range(5):
    nx=[]
    for w,m in prog:
        for n,o in OP.items():
            c=comp(m,o)
            if len(c)<=64 and not any(igual(c,z) for _,z in dist):dist.append((w+(n,),c));nx.append((w+(n,),c))
    prog=nx
c=collections.Counter();sin=[]
for r in rows:
    if exacto(r['model']):
        M=[(z['0'][0],int(z['0'][1]),z['1'][0],int(z['1'][1])) for z in r['model']]
        w=next((w for w,m in dist if igual(M,m)),None);c[w]+=1
        if w is None:sin.append(r['seed'])
print('programas de flujo distintos probados',len(dist));print('casos -> programa H91',dict(c),'sin programa',sin)
