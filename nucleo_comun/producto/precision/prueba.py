import numpy as np, itertools, json
R={}
def orden(a,p):   # orden fijo: mayor reducción primero; empates por índice
    l=sorted((-abs(a[i])*2.0**-(j+1),j,i) for i in range(len(a)) for j in range(p))
    return [i for _,_,i in l]
def bits(x,p): return (x[:,None]>>np.arange(p-1,-1,-1))&1
def voraz(a,x,p,th,o):
    # aritmética entera: a enteros, x enteros, th entero. sí <=> S>=th
    b=[0]*len(a); M=(1<<p)-1
    L=sum(int(v)*M for v in a if v<0); W=sum(abs(int(v)) for v in a)*M
    B=bits(x,p); t=0
    while True:
        if L>=th: return t,1
        if L+W<th: return t,0
        i=o[t]; u=1<<(p-1-b[i]); v=int(a[i]); bit=int(B[i,b[i]]); b[i]+=1; t+=1
        L+= v*u*bit if v>0 else -v*u*(1-bit); W-=abs(v)*u
def cert(a,x,p,th):
    # mínimo exacto por programación dinámica: menor residuo para cada total de bits; devuelve C y un reparto
    S=int(a@x); si=S>=th; m=S-th if si else th-1-S
    n=len(a); INF=1<<60; f=np.array([0]); esc=[]
    for i in range(n):
        r=[]
        for b in range(p+1):
            c=int(x[i])&((1<<(p-b))-1); w=(1<<(p-b))-1
            r.append(abs(int(a[i]))*(c if (a[i]>0)==si else w-c))
        g=np.full((p+1,len(f)+p),INF)
        for b in range(p+1): g[b,b:b+len(f)]=f+r[b]
        esc.append(g.argmin(0)); f=g.min(0)
    C=int(np.argmax(f<=m)); t=C; bb=[0]*n
    for i in range(n-1,-1,-1): bb[i]=int(esc[i][t]); t-=bb[i]
    return C,bb,si
def extra(a,x,p,bb,si):
    B=bits(x,p); e=0
    for i,b in enumerate(bb):
        util=1 if (a[i]>0)==si else 0
        k=b
        while k<p:
            k+=1
            if B[i,k-1]==util: break
        e+=k-b
    return e
# 1. exhaustivo
viol=0;tot=0;mal=0;just=0;maxe=0
for n,p,As in [(2,3,[(1,1),(1,-1),(2,1),(3,-2),(5,1)]),(3,2,[(1,1,1),(3,-2,1),(4,2,-1)]),(3,3,[(1,1,1),(3,-2,1)])]:
    for a in As:
        a=np.array(a);o=orden(a,p);M=2**p-1
        lo=int(a[a<0].sum())*M;hi=int(a[a>0].sum())*M
        for x in itertools.product(range(2**p),repeat=n):
            x=np.array(x)
            for th in range(lo,hi+2):
                Q,d=voraz(a,x,p,th,o);C,bb,si=cert(a,x,p,th);e=extra(a,x,p,bb,si)
                tot+=1;viol+=Q>C+e;mal+=d!=int(si);just+=Q==C+e and Q>C;maxe=max(maxe,Q-C)
R['exhaustivo']=dict(casos=tot,violaciones=viol,decisiones_mal=mal,cota_justa=just,max_exceso=maxe);print(R['exhaustivo'],flush=True)
# 2. lineal: cáncer y sintético
from sklearn.datasets import load_breast_cancer,load_digits
from sklearn.linear_model import LogisticRegression
def lineal(nom,a,th,T,E,p):
    o=orden(a,p);n=len(a);N=n*p;M=(1<<p)-1
    def curva(X):   # estimación por punto medio para cada presupuesto t (orden óptimo)
        out=np.zeros((len(X),N+1))
        for r,x in enumerate(X):
            B=bits(x,p);b=[0]*n;m=float((a*M/2).sum());out[r,0]=m
            for t,i in enumerate(o):
                u=1<<(p-1-b[i]);m+=float(a[i])*u*(B[i,b[i]]-.5);b[i]+=1;out[r,t+1]=m
        return out
    cT,cE=curva(T),curva(E);dT=(T@a)>=th;dE=(E@a)>=th
    dif=lambda c,d:((c>=th)!=d[:,None]).sum(0)
    fT,fE=dif(cT,dT),dif(cE,dE)
    t0=next(t for t in range(N+1) if fT[t:].sum()==0)
    # uniforme
    def uni(X,b): s=p-b;return ((X>>s)*(1<<s)+((1<<s)-1)/2)@a>=th
    b0=next(b for b in range(p+1) if all((uni(T,c)==dT).all() for c in range(b,p+1)))
    # cascada
    best=None
    for t in range(N+1):
        ma=abs(cT[:,t]-th);w=(cT[:,t]>=th)!=dT;tau=ma[w].max() if w.any() else -1.
        co=t+(N-t)*(ma<=tau).mean()
        if best is None or co<best[0]: best=(co,t,tau)
    _,t,tau=best;ma=abs(cE[:,t]-th);rep=ma<=tau
    q=[];cc=[];ee=[];bad=0;lock=[]
    for x,d in zip(E,dE):
        Q,r=voraz(a,x,p,th,o);C,bb,si=cert(a,x,p,th);q.append(Q);cc.append(C);ee.append(extra(a,x,p,bb,si));bad+=r!=int(d)
        for D in range(p+1):
            s=p-D;Lx=(x>>s)<<s;w=(1<<s)-1
            L=int(a@Lx)+int(a[a<0].sum())*w;U=int(a@Lx)+int(a[a>0].sum())*w
            if L>=th or U<th: lock.append(D*n);break
    q,cc,ee=map(np.array,(q,cc,ee))
    R[nom]=dict(examen=len(E),total=N,exacto=q.mean(),exacto_mal=int(bad),por_planos=float(np.mean(lock)),minimo_C=cc.mean(),cota_media=(cc+ee).mean(),violaciones=int((q>cc+ee).sum()),
      p95=float(np.percentile(q,95)),uniforme=b0*n,uniforme_mal=int((uni(E,b0)!=dE).sum()),fijo_optimo=t0,fijo_mal=int(fE[t0]),
      cascada=float(t+(N-t)*rep.mean()),cascada_param=[t,float(tau)],cascada_mal=int((((cE[:,t]>=th)!=dE)&~rep).sum()))
    print(nom,R[nom],flush=True)
rng=np.random.default_rng(0)
X,y=load_breast_cancer(return_X_y=True);P=rng.permutation(len(X));k=len(X)//3;A,B_,C_=P[:k],P[k:2*k],P[2*k:]
p=12;lo,hi=X[A].min(0),X[A].max(0);Z=np.clip(np.rint((X-lo)/(hi-lo)*(2**p-1)),0,2**p-1).astype(np.int64)
m=LogisticRegression(max_iter=2000).fit(Z[A]/(2**p-1),y[A]);sc=4096/abs(m.coef_).max()
a=np.rint(m.coef_[0]*sc).astype(np.int64);th=int(np.ceil(-m.intercept_[0]*sc*(2**p-1)))
R['acierto_cancer']=float((((Z[C_]@a)>=th)==y[C_]).mean())
lineal('cancer',a,th,Z[B_],Z[C_],p)
for nom,a in [('sint_iguales',np.where(np.arange(32)%2,100,-100)),('sint_decrecientes',np.rint(4000*.8**np.arange(32)).astype(int)*np.where(np.arange(32)%2,1,-1))]:
    a=a.astype(np.int64);a=np.where(a==0,1,a);p=8;X=rng.integers(0,256,(600,32));lineal(nom,a,int(a.sum()*255//2),X[:300],X[300:],p)
# 3. dígitos: argmax por planos
X,y=load_digits(return_X_y=True);Z=np.minimum(X,15).astype(np.int64);P=rng.permutation(len(X));k=len(X)//3
m=LogisticRegression(max_iter=3000).fit(Z[P[:k]],y[P[:k]]);W=np.rint(m.coef_*1000).astype(np.int64);c=np.rint(m.intercept_*1000).astype(np.int64)
def planos(X):
    ref=(X@W.T+c).argmax(1);res=np.full(len(X),4);ap=np.zeros((5,len(X)),bool)
    for D in range(4,-1,-1):
        s=4-D;Lx=(X>>s)<<s;w=(1<<s)-1;s0=Lx@W.T+c;ap[D]=((Lx+w/2)@W.T+c).argmax(1)==ref
        for r in range(len(X)):
            k=ref[r];dW=W[k]-W;L=s0[r,k]-s0[r]+np.minimum(dW,0).sum(1)*w
            if all(L[j]>0 for j in range(10) if j!=k): res[r]=D
    return res,ap
_,aT=planos(Z[P[k:2*k]]);r,aE=planos(Z[P[2*k:]])
D0=next(D for D in range(5) if aT[D:].all())
R['digitos']=dict(total=4,exacto_por_planos=float(r.mean()),reparto=np.bincount(r,minlength=5).tolist(),fijo=D0,fijo_mal=int((~aE[D0]).sum()),fallos_ajuste=(~aT).sum(1).tolist(),fallos_examen=(~aE).sum(1).tolist())
print(R['digitos'])
json.dump(R,open('resultados.json','w'),indent=1,default=float)
