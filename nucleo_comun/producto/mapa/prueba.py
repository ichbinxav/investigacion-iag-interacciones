import numpy as np, csv, json
from math import log
from scipy.stats import binom
def corre(p,L,U,N,b,c):
    """L: aceptar si f<=L[n]; U: rechazar si f>=U[n]. Devuelve P(rechazar), E[n]"""
    v=np.zeros(N+2); v[0]=1; rej=0; en=0
    for n in range(1,N+1):
        v[1:]=v[1:]*(1-p)+v[:-1]*p; v[0]*=1-p
        if n==N: en+=n*v.sum(); rej+=v[c:].sum(); break
        if n%b==0:
            l,u=int(L[n]),int(U[n])
            if u<=N: s=v[u:].sum(); rej+=s; en+=n*s; v[u:]=0
            if l>=0: s=v[:l+1].sum(); en+=n*s; v[:l+1]=0
    return rej,en
def fijo(p0,p1,a=.05):
    n=20
    while 1:
        c=int(binom.isf(a,n,p0))+1
        if binom.cdf(c-1,n,p1)<=a: return n,c
        n+=1
def limites(p0,p1,A,B,N):
    n=np.arange(N+1); x=log(p1/p0); y=log((1-p1)/(1-p0))
    return np.floor((-B-n*y)/(x-y)+1e-12), np.ceil((A-n*y)/(x-y)-1e-12), int(np.ceil(-N*y/(x-y)))
def wald(p0,p1,b,N):
    def f(A,B):
        L,U,c=limites(p0,p1,A,B,N); return L,U,N,b,c
    A=B=log(19)
    for _ in range(4):
        for cual in (0,1):
            lo,hi=.3,5.
            for _ in range(11):
                m=(lo+hi)/2
                r=corre(p0,*f(m,B))[0] if cual==0 else 1-corre(p1,*f(A,m))[0]
                if r<=.05: hi=m
                else: lo=m
            if cual==0:A=hi
            else:B=hi
    # la ultima pasada puede mover alfa: se ensanchan ambos hasta cumplir
    while corre(p0,*f(A,B))[0]>.05 or 1-corre(p1,*f(A,B))[0]>.05: A+=.01;B+=.01
    return f(A,B)
def dos(p0,p1,Nf):
    best=None
    for n1 in range(int(.2*Nf),int(.85*Nf),max(5,Nf//25)):
        k=np.arange(n1+1); q0,q1=binom.pmf(k,n1,p0),binom.pmf(k,n1,p1)
        for g in (.05,.15,.3,.5,.7):
            for h in (.05,.15,.3,.5,.7):
                r=int(binom.isf(.05*g,n1,p0))+1; a=int(binom.ppf(.05*h,n1,p1))-1
                if a>=r-1: continue
                m=np.arange(a+1,r); e0=binom.sf(r-1,n1,p0); e1=binom.cdf(a,n1,p1) if a>=0 else 0
                for N in range(max(n1+5,int(.9*Nf)),int(1.6*Nf),max(5,Nf//40)):
                    c=np.arange(a+1,N//3)
                    R0=e0+(binom.sf(c[:,None]-1-m,N-n1,p0)*q0[m]).sum(1)
                    ok=np.where(R0<=.05)[0]
                    if not len(ok): continue
                    c=c[ok[0]]
                    if e1+(binom.cdf(c-1-m,N-n1,p1)*q1[m]).sum()<=.05:
                        E=[n1+(N-n1)*q0[m].sum(), n1+(N-n1)*q1[m].sum()]
                        if best is None or sum(E)<sum(best[0]): best=(E,n1,N,a,r,int(c))
                        break
    return best
def kl(a,b): return a*log(a/b)+(1-a)*log((1-a)/(1-b))
out=[]
for p0,p1 in ((.02,.05),(.10,.15),(.01,.03)):
    pm=(p0+p1)/2; Nf,cf=fijo(p0,p1); r=dict(p0=p0,p1=p1,fijo=Nf)
    n=np.arange(Nf+1); L=cf-1-(Nf-n); U=np.full(Nf+1,cf)
    r['fijo_inevitable']=[corre(p,L,U,Nf,1,cf)[1] for p in (p0,pm,p1)]
    E,n1,N,a,s,c=dos(p0,p1,Nf); q=binom.cdf(s-1,n1,pm)-binom.cdf(a,n1,pm)
    r['dos_etapas']=[E[0],n1+(N-n1)*q,E[1]]; r['dos_diseno']=[n1,N,a,s,c]
    for b in (1,25):
        d=wald(p0,p1,b,2*Nf//25*25); z=[corre(p,*d) for p in (p0,pm,p1)]
        r[f'wald_{b}']=dict(casos=[x[1] for x in z],riesgos=[z[0][0],1-z[2][0]],maximo=d[2])
    r['suelo']=[kl(.05,.95)/kl(p0,p1),None,kl(.95,.05)/kl(p1,p0)]
    r['ahorro_25']=[1-w/min(x,y,Nf) for w,x,y in zip(r['wald_25']['casos'],r['fijo_inevitable'],r['dos_etapas'])]
    out.append(r); print(json.dumps(r),flush=True)
    json.dump(out,open('prueba_a.json','w'),indent=1)
D=list(csv.reader(open('notas.csv')))[1:]; S=np.array([[int(x) for x in d[1:]] for d in D],float)
g=np.random.default_rng(1); M=20000; pos=np.zeros((M,len(D)))
for i in range(M):
    t=np.clip(S+g.integers(-1,2,S.shape),0,4)@g.dirichlet(np.ones(4))+g.uniform(0,1e-6,len(D))
    pos[i]=(-t).argsort().argsort()+1
res=[dict(sector=d[0],media=float(S[i].mean()),primero=float((pos[:,i]==1).mean()),top3=float((pos[:,i]<=3).mean()),fuera10=float((pos[:,i]>10).mean())) for i,d in enumerate(D)]
res.sort(key=lambda x:-x['top3']); json.dump(res,open('prueba_b.json','w'),indent=1)
for x in res: print(x)
