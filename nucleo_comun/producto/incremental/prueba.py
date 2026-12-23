import numpy as np, json, time, math
from sklearn.datasets import load_digits
T0=time.time(); d=load_digits(); g=np.random.default_rng(0); p=g.permutation(1797)
X=d.data[p]; y=d.target[p]; P,yp=X[:1000],y[:1000]; AJ,EX=X[1000:1200],X[1200:]
n,dim=P.shape; ORD=n*math.log2(n); EPS=1e-9
def flujo(Z,S,ruido,T,sem):
    r=np.random.default_rng(sem); q=r.permutation(len(Z)); out=[]
    k=0
    while len(out)<T:
        a,b=Z[q[k%len(q)]],Z[q[(k+1)%len(q)]]; out+= [a+(b-a)*s/S for s in range(S)]; k+=1
    F=np.array(out[:T]); return F+ruido*r.normal(size=F.shape)
def prep(F):
    D=np.sqrt(np.maximum((F**2).sum(1)[:,None]+(P**2).sum(1)-2*F@P.T,0))
    C=np.stack([D[:,yp==c].min(1) for c in range(10)],1)
    G=np.sqrt(np.maximum((F**2).sum(1)[:,None]+(F**2).sum(1)-2*F@F.T,0))
    return D,C,G,C.argmin(1)
def rehace_margen(DD,K,cruz):
    D,C,G,v=DD; A=[]; cost=0; mal=0; ev=0
    for t in range(len(v)):
        r=None
        if A:
            dd=G[t,A]; cost+=len(A)*dim
            if cruz:
                hi=(C[A]+dd[:,None]).min(0); lo=(C[A]-dd[:,None]).max(0); cost+=20*len(A)+10
                c=int(hi.argmin()); 
                if hi[c]+EPS<np.delete(lo,c).min(): r=c
            else:
                S=np.sort(C[A],1); cost+=len(A); ok=np.where((S[:,1]-S[:,0])/2>dd+EPS)[0]
                if len(ok): r=v[A[ok[0]]]
        if r is None: r=v[t]; cost+=n*dim+n; ev+=1; A=(A+[t])[-K:]
        mal+=r!=v[t]
    return cost,mal,ev
def poda(DD,ref,K):   # K=0: sin margen
    D,C,G,v=DD; cost=n*dim+ORD; mal=0; ev=1; a=0; o=D[0].argsort(); da=D[0][o]; yo=yp[o]
    s=np.sort(C[0]); A=[(0,(s[1]-s[0])/2,v[0])]
    for t in range(1,len(v)):
        if K:
            r=None
            for (b,rad,c) in A[::-1]:       # la mas reciente primero
                cost+=dim+1
                if rad>G[t,b]+EPS: r=c; break
            if r is not None: mal+=r!=v[t]; continue
        ev+=1; de=G[t,a]; cost+=dim if not(K and any(b==a for b,_,_ in A)) else 0
        x=D[t][o]; m1=np.minimum.accumulate(x); lb=da-de-EPS
        if K:  # seguir hasta conocer tambien la mejor distancia de otra clase
            c=yo[int(x.argmin())]; m=np.minimum.accumulate(np.where(yo!=c,x,np.inf))
        else: m=m1
        w=np.where(lb[1:]>=m[:-1])[0]; k=int(w[0])+1 if len(w) else n
        j=int(x[:k].argmin()); r=yo[j]; mal+=r!=v[t]; cost+=k*(dim+2)
        if K:
            z=np.where(yo[:k]!=r,x[:k],np.inf).min(); A=(A+[(t,(z-x[j])/2,r)])[-K:]
        if k>ref: cost+=(n-k)*dim+ORD; a=t; o=D[t].argsort(); da=D[t][o]; yo=yp[o]
    return cost,mal,ev
REF=[10,30,100,300,1000]; KS=[1,2,4,8,16]; res=[]
for S in (80,20,5):
  for ru in (0,.3):
    if time.time()-T0>25: print('corte por tiempo'); break
    aj=prep(flujo(AJ,S,ru,400,1)); mejor=lambda f,L:min(L,key=lambda a:f(aj,*a)[0])
    M={'margen1':(rehace_margen,(1,False)),'cruzada':(rehace_margen,mejor(rehace_margen,[(k,True) for k in KS])),
       'poda':(poda,mejor(poda,[(r,0) for r in REF])),'poda+1':(poda,mejor(poda,[(r,1) for r in REF])),
       'propuesta':(poda,mejor(poda,[(r,k) for r in REF for k in KS[1:]]))}
    for sem in (11,12):
        T=1200; e=prep(flujo(EX,S,ru,T,sem)); base=T*(n*dim+n); f=dict(S=S,ruido=ru,sem=sem)
        for k,(fn,a) in M.items():
            c,m,ev=fn(e,*a); f[k]=dict(pct=round(100*c/base,3),mal=int(m),evaluadas=ev,par=list(a))
        res.append(f); json.dump(res,open('resultados.json','w'),indent=0)
        print(S,ru,sem,{k:(f[k]['pct'],f[k]['mal'],f[k]['evaluadas'],f[k]['par']) for k in M},flush=True)
print('segundos',round(time.time()-T0,1))
