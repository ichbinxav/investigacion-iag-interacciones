import itertools, json, numpy as np
from math import comb
from functools import lru_cache
rng=np.random.default_rng(0); R={}
def guarda(): json.dump(R,open('resultados.json','w'),indent=1,ensure_ascii=False)
def optimo(P,F,n,q,lam):
    """min E[lecturas]+lam*error sobre todas las estrategias. P,F: tablas q^n"""
    @lru_cache(None)
    def V(e):
        ix=tuple(slice(None) if a<0 else a for a in e)
        p=np.atleast_1d(P[ix]).ravel(); f=np.atleast_1d(F[ix]).ravel(); w=p.sum()
        if w==0: return 0.
        b=lam*(w-np.bincount(f,weights=p).max())
        for i in range(n):
            if e[i]<0: b=min(b,w+sum(V(e[:i]+(a,)+e[i+1:]) for a in range(q)))
        return b
    return V((-1,)*n)
# A
peor=9; malos=0; cuentas=0; n=3; utiles=0
for t in range(300):
    q=2+t%2; K=2+(t//2)%2
    P=rng.dirichlet(np.full(q**n,[.3,1,5,50][t%4])).reshape((q,)*n)
    if t%3==0:
        F=np.indices(P.shape).sum(0)%K
    else: F=rng.integers(0,K,P.shape)
    eta=np.zeros((n,)+P.shape)                      # error inevitable si solo falta i
    for i in range(n):
        s=P.sum(i,keepdims=True); m=np.max([(P*(F==a)).sum(i,keepdims=True) for a in range(K)],0)
        eta[i]=np.broadcast_to(1-m/s,P.shape)
    mn=eta.min(0)
    for h in np.unique(mn[mn>1e-9]):
        PB=P[mn<h-1e-12].sum(); v=optimo(P,F,n,q,n/h); cuentas+=1
        d=v-n*(1-PB); peor=min(peor,d); malos+=d<-1e-9; utiles+=PB<.5
R['A']=dict(comprobaciones=cuentas,utiles=int(utiles),incumplen=int(malos),holgura_minima=peor); guarda()
# B: V(lam)=min(n, lam*(K-1)/K)
d=0
for K,n in [(2,2),(2,3),(2,4),(3,2),(3,3),(4,3)]:
    P=np.full((K,)*n,K**-n*1.); F=np.indices(P.shape).sum(0)%K
    for lam in [.5,1,n*.7,n*K/(K-1),2*n,9*n]: d=max(d,abs(optimo(P,F,n,K,lam)-min(n,lam*(K-1)/K)))
R['B']=dict(dif_max=d); guarda()
# C: coste en la situacion normal + lam*fallo medio. Camino normal: solo importa el conjunto leido; se recorre entero
d=0;c=0
for n in range(1,7):
    for k in range(1,n+1):
        A=[set(a) for a in itertools.combinations(range(n),k)]
        for lam in [.5,1,2,n,2*n,5*n,50*n]:
            bruto=min(len(M)+lam*np.mean([not(a&set(M)) for a in A]) for m in range(n+1) for M in itertools.combinations(range(n),m))
            form=min(m+lam*comb(n-m,k)/comb(n,k) for m in range(n+1)); d=max(d,abs(bruto-form)); c+=1
        h=[comb(n-m,k)/comb(n,k) for m in range(n+1)]; assert all(np.diff(h,2)>=-1e-12)
R['C']=dict(casos=c,dif_max=d)
def frac(n,k,b):
    h=[comb(n-m,k)/comb(n,k) for m in range(n+1)]
    m=next(m for m in range(n+1) if h[m]<=b)
    return 0. if m==0 else (m-1+(h[m-1]-b)/(h[m-1]-h[m]))/n
R['C_tabla']={f'n={n},k={k}':[round(frac(n,k,b),4) for b in (.05,.01,.001,1e-6)] for n in (100,10000) for k in (1,2,3,5,7,10,20,50)}
R['C_kmin50']={f'n={n}':[next(k for k in range(1,n+1) if frac(n,k,b)<=.5) for b in (.05,.01,.001,1e-6)] for n in (20,100,10000)}; guarda()
# D: solo orden relativo; estado = orden relativo de los leidos (intercambiables)
d=0
for n in range(2,6):
    perms=list(itertools.permutations(range(n)))
    for lam in [.5,n*.8,n*n/(n-1),1.5*n,3*n,20*n]:
        def V(grupo,j):
            w=len(grupo)/len(perms); g=max(sum(p[i]==n-1 for p in grupo) for i in range(n))
            b=lam*(len(grupo)-g)/len(perms)
            if j<n:
                sub={}
                for p in grupo: sub.setdefault(sum(p[i]<p[j] for i in range(j)),[]).append(p)
                b=min(b,w+sum(V(s,j+1) for s in sub.values()))
            return b
        d=max(d,abs(V(perms,0)-min(n,lam*(n-1)/n)))
R['D']=dict(dif_max=d); guarda()
# E: maximo de n uniformes de ley conocida; rejilla para el maximo visto
R['E']=[]
for n in (20,200):
    G=4000; u=np.linspace(0,1,G+1)**(1/n); mid=(u[1:]+u[:-1])/2; w=np.diff(u)
    for lam in [n*x for x in (1,2,5,10,20,30,50,100,300,1000)]:
        C=np.zeros(G); E=np.zeros(G)
        for j in range(n-1,0,-1):
            c=1+u[1:]*C+np.r_[np.cumsum((w*C)[::-1])[::-1][1:],0]; e=u[1:]*E+np.r_[np.cumsum((w*E)[::-1])[::-1][1:],0]
            s=1-mid**(n-j); para=lam*s<=c+lam*e
            C=np.where(para,0,c); E=np.where(para,s,e)
        R['E'].append(dict(n=n,error=float((w*E).sum()),ahorro=1-float(1+(w*C).sum())/n))
guarda()
# F
R['F']=[]
n=6; q=.05; I=np.indices((2,)*n); P=np.where(I==1,q,1-q).prod(0); F=I.sum(0)%2
for lam in [n*x for x in (2,5,8,12,16,20,25)]:
    v=optimo(P,F,n,2,lam); R['F'].append(dict(lam=lam,V=v,cota=max(0,min(n,lam*q)),cumple=bool(v>=min(n,lam*q)-1e-9)))
guarda(); print(json.dumps(R,indent=0,ensure_ascii=False))
# E bis: simulacion independiente de una regla sencilla (parar si el riesgo restante <= c), sin rejilla
R['E_sim']=[]
for n in (20,200):
    X=rng.random((20000,n)); M=np.maximum.accumulate(X,1); m=n-np.arange(1,n+1)
    r=1-M**m
    for c in (.02,.05,.1,.2):
        j=(r<=c).argmax(1); R['E_sim'].append(dict(n=n,corte=c,error=float((M[np.arange(20000),j]<M[:,-1]).mean()),ahorro=float(1-(j+1).mean()/n)))
guarda(); print(json.dumps(R['E'])); print(json.dumps(R['E_sim']))
