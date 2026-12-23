"""Busca un plan fijo de DOS estimulos que separe las 2632 reglas de H140.
x creciente, y decreciente (obligatorio: si x_i<=x_j y y_i<=y_j, min(i,j)=copia i en ambos).
Recocido sobre el numero de choques. Uso: dos_estimulos.py semilla segundos salida.json"""
import sys,time,json,random,math
import numpy as np
from itertools import combinations
seed,limit,out=int(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
N=16;D=np.arange(-3,4)
I=np.array([(i,j) for i,j in combinations(range(N),2)]);A,B=I.T
def base(v):
    return np.concatenate([v,np.minimum(v[A],v[B]),np.maximum(v[A],v[B]),np.abs(v[A]-v[B])])
def cost(x,y):
    u=np.clip(base(x)[:,None]+D,0,127);w=np.clip(base(y)[:,None]+D,0,127)
    return 2632-np.count_nonzero(np.bincount((u*128+w).ravel(),minlength=16384))
r=random.Random(seed);t0=time.time();best=None;n=0
while time.time()-t0<limit:
    x=np.array(sorted(r.sample(range(128),N)));y=np.array(sorted(r.sample(range(128),N),reverse=True))
    c=cost(x,y);T=6.0
    for it in range(60000):
        n+=1;T=6.0*(0.05/6)**(it/60000)
        v=(x if r.random()<.5 else y);k=r.randrange(N);old=v.copy()
        if r.random()<.75:v[k]+=r.choice([-4,-3,-2,-1,1,2,3,4])
        else:v[k]=r.randrange(128)
        s=np.sort(v)
        if v[k]<0 or v[k]>127 or np.any(np.diff(s)==0):v[:]=old;continue
        v[:]=s if v is x else s[::-1]
        d=cost(x,y)
        if d<=c or r.random()<math.exp((c-d)/T):
            c=d
            if best is None or c<best[0]:best=(int(c),x.tolist(),y.tolist());print(round(time.time()-t0),n,best[0],flush=True)
            if c==0:break
        else:v[:]=old
        if time.time()-t0>limit:break
    if best[0]==0:break
json.dump(dict(seed=seed,choques=best[0],x=best[1],y=best[2],evaluaciones=n),open(out,'w'))
print(best)
