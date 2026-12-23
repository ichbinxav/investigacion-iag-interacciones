"""PHI-11/20 (nadie de estas areas lo miro): 34,11 % menos longitud y 104,38 % mas expansiones. ¿Encaja con modulo 31 y con que regla de parada?"""
import numpy as np
O=[(1,1),(2,0),(3,0)]; M=[(9,0),(4,0),(2,2)]
def b(p,ops):
    L={(1,0):0}; gen={(1,0):0}; c=[(1,0)]; n=0
    for s in c:
        for u,v in ops:
            n+=1; t=(u*s[0]%p,(u*s[1]+v)%p)
            if t not in L: L[t]=L[s]+1; gen[t]=n; c.append(t)
    k={s:i for i,s in enumerate(c)}; return np.array([[L[s],len(ops)*k[s],gen[s]] for s in sorted(L)],float)
for p in (31,43,61):
    x,y=b(p,O),b(p,O+M); g=np.random.default_rng(1); R=[]
    for _ in range(4000):
        i=g.integers(0,len(x),200); a,c=x[i].sum(0),y[i].sum(0); R.append(100*(c/a-1))
    R=np.array(R); print(f"p={p}, 200 objetivos al azar: longitud {R[:,0].mean():.1f} ± {R[:,0].std():.1f} %; expansiones parando al extraer {R[:,1].mean():+.1f} ± {R[:,1].std():.1f} %, al generar {R[:,2].mean():+.1f} ± {R[:,2].std():.1f} %  (documento -34,11 y +104,38)")
