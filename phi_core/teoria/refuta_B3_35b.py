# Rival de un solo lado cuando h NO esta en el lenguaje: "y" => g>=y. Entre las que no fallan nunca hacia ese lado, la que menos veces vale 1.
import importlib.util,os,sys,io,contextlib,itertools as I,numpy as np
r=np.random.default_rng(778); n=12; X=((np.arange(4096)[:,None]>>np.arange(n))&1).astype(np.int8)
P=[np.zeros(4096),np.ones(4096)]+[X[:,i] for i in range(n)]
for k in (2,3):
    for S in I.combinations(range(n),k):
        s=X[:,S].sum(1); P+=[(s==k)*1,(s>0)*1,s%2]+([(s>=2)*1] if k==3 else [])
P=np.array(P).astype(np.int32); med=[i for i in range(len(P)) if .2<P[i].mean()<.8]
def info(G,y):
    a=(G@y)/len(y); g=G.mean(1); h=y.mean(); t=0
    for p,q in ((a,g*h),(g-a,g*(1-h)),(h-a,(1-g)*h),(1-g-h+a,(1-g)*(1-h))): t=t+np.where(p>1e-9,p*np.log2(np.maximum(p,1e-12)/np.maximum(q,1e-12)),0)
    return t
for p,N in ((.5,30),(.5,60),(.3,60),(.3,120)):
    t=np.zeros(2)
    for _ in range(300):
        i=r.choice(med); x=r.choice(4096,N,replace=False); G=P[:,x]; y=G[i]&(r.random(N)<p)
        s=np.where((G>=y).all(1),-G.mean(1),-9); t+=[info(G,y).argmax()==i,s.argmax()==i]
    print('y',p,N,'informacion %.2f  un solo lado %.2f'%tuple(t/300))
