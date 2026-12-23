import numpy as np, itertools, time, resource
t0=time.time()
def lse(z,ax=-1):
    m=z.max(ax,keepdims=True); return (m+np.log(np.exp(z-m).sum(ax,keepdims=True))).squeeze(ax)
def sm(z):
    e=np.exp(z-z.max(-1,keepdims=True)); return e/e.sum(-1,keepdims=True)
def inst(S,n,T,sig,hi,label,seed,dim=8):
    r=np.random.default_rng(seed)
    W=r.normal(size=(S,n,dim))*1.2; h=r.normal(size=(S,T,dim))
    El=r.normal(size=(S,n,dim))*sig; Eh=El*0+r.normal(size=(S,n,dim))*sig*hi
    f=lambda M:np.einsum('stk,sik->sti',h,M)/np.sqrt(dim)*2
    z=f(W); c=f(W+El); d=f(W+Eh)-c; p=sm(z)
    if label:
        g=r.gumbel(size=z.shape); y=(z+g).argmax(-1); p=np.eye(n)[y]
    return c,d,p
ent=lambda p:np.where(p>0,p*np.log(np.maximum(p,1e-300)),0).sum(-1)
def F(c,d,p,x):  # x (S,n)
    return (lse(c+x[:,None]*d)-(p*(c+x[:,None]*d)).sum(-1)+ent(p)).mean(1)
def lmo(g,K,clip=True):
    s=np.sort(g,1)[:,:K]; return (np.minimum(s,0) if clip else s).sum(1)
def proj(v,K):
    x=np.clip(v,0,1); bad=x.sum(1)>K
    lo=np.zeros(len(v)); hi=np.maximum(v.max(1),1e-9)
    for _ in range(45):
        m=(lo+hi)/2; b=np.clip(v-m[:,None],0,1).sum(1)>K; lo=np.where(b,m,lo); hi=np.where(b,hi,m)
    return np.where(bad[:,None],np.clip(v-hi[:,None],0,1),x)
def chord(c,d,p,K):
    q=sm(c); a=q*np.expm1(d); s=np.sort(a,-1)
    A=np.minimum(s[...,:K],0).sum(-1); B=np.maximum(s[...,-K:],0).sum(-1)
    sl=(np.log1p(B)-np.log1p(A))/np.maximum(B-A,1e-15)
    con=(np.log1p(A)-sl*A).mean(1); lin=(sl[...,None]*a-p*d).mean(1)
    f0=F(c,d,p,np.zeros(c[:,0].shape)); return f0+con,lin
def solve(c,d,p,K,lam=0,it=600):
    con,lin=chord(c,d,p,K)
    L=(1-lam)*(d**2).max(-1).mean(1)*.5+1e-12
    def G(x): return (1-lam)*((sm(c+x[:,None]*d)-p)*d).mean(1)+lam*lin
    def V(x): return (1-lam)*F(c,d,p,x)+lam*(con+(lin*x).sum(1))
    x=np.full(c[:,0].shape,K/c.shape[-1]); y=x;t=1;lb=np.full(len(x),-np.inf)
    for k in range(it):
        xn=proj(y-G(y)/L[:,None],K); tn=(1+np.sqrt(1+4*t*t))/2
        y=xn+(t-1)/tn*(xn-x); x,t=xn,tn
        if k%150==149:
            g=G(x); lb=np.maximum(lb,V(x)+lmo(g,K)-(g*x).sum(1)); y=x;t=1
    return x,V(x),lb
def fw(c,d,p,K,it=200):
    x=np.zeros(c[:,0].shape);lb=np.full(len(x),-np.inf); lbbad=lb.copy()
    for k in range(it):
        g=((sm(c+x[:,None]*d)-p)*d).mean(1); f=F(c,d,p,x)
        lb=np.maximum(lb,f+lmo(g,K)-(g*x).sum(1)); lbbad=np.maximum(lbbad,f+lmo(g,K,False)-(g*x).sum(1))
        s=np.zeros_like(x); ix=np.argsort(g,1)[:,:K]; np.put_along_axis(s,ix,1.,1); s*=(g<0)
        x=x+2/(k+2)*(s-x)
    return lb,lbbad
def allsub(n,K):
    return np.array([[i in s for i in range(n)] for k in range(K+1) for s in itertools.combinations(range(n),k)],float)
def enum(c,d,p,X):
    # lse(c+x d) via linear aggregated sum = also tests identity B
    q=sm(c);a=q*np.expm1(d); u=np.einsum('sti,mi->stm',a,X)
    base=F(c,d,p,np.zeros(c[:,0].shape))
    return base[:,None]+(np.log1p(u)-np.einsum('sti,mi->stm',p*d,X)).mean(1)
def top(score,K): # biggest positive score
    s=np.zeros_like(score); np.put_along_axis(s,np.argsort(-score,1)[:,:K],1.,1); return s*(score>0)
def run(name,n,K,T,sig,hi,label=False,S=80,seed=0):
    c,d,p=inst(S,n,T,sig,hi,label,seed); X=allsub(n,K); E=enum(c,d,p,X)
    # identity check, direct
    chk=max(abs(F(c,d,p,np.repeat(X[j:j+1],S,0))-E[:,j]).max() for j in range(0,len(X),max(1,len(X)//40)))
    opt=E.min(1); f0=E[:,0]; den=f0-opt+1e-15
    x,fx,lb=solve(c,d,p,K); con,lin=chord(c,d,p,K); lc=con+lmo(lin,K)
    fl,fb=fw(c,d,p,K)
    best=np.maximum(lb,lc)
    for lam in (.2,.4,.6,.8): best=np.maximum(best,solve(c,d,p,K,lam,300)[2])
    # heuristics
    q=sm(c); ind=np.stack([f0-F(c,d,p,np.repeat(np.eye(n)[i:i+1],S,0)) for i in range(n)],1)
    pp=p; fis=(pp*(1-pp)*d**2).mean(1) if not label else (q*(1-q)*d**2).mean(1)
    r=top(x*(x>1e-6),K); 
    def loc(r):
        r=r.copy()
        for s in range(S):
            for _ in range(20):
                D=np.abs(X-r[s]).sum(1); ok=(D<=1)|((D==2)&(X.sum(1)==r[s].sum())); j=np.where(ok,E[s],9e9).argmin()
                if E[s,j]>=F(c[s:s+1],d[s:s+1],p[s:s+1],r[s:s+1])[0]-1e-13: break
                r[s]=X[j]
        return r
    res={k:F(c,d,p,v) for k,v in dict(indiv=top(ind,K),fisher=top(fis,K),round=r,round_swap=loc(r)).items()}
    med=lambda v:np.median(v/den)
    print(f"\n{name}: n{n} K{K} T{T} sig{sig} hi{hi} label{label} | id err {chk:.1e} | f0-opt med {np.median(den):.4f}, opt med {np.median(opt):.4f}")
    print(f"  violations convex {(lb>opt+1e-10).sum()} fwopen {(fl>opt+1e-10).sum()} chord {(lc>opt+1e-10).sum()} UNCLIPPED-LMO {(fb>opt+1e-10).sum()} | cert resid max {(fx-lb).max():.1e}, fw200 med slack/(f0-opt) {med(fx-fl):.3f}")
    print(f"  gap/(f0-opt) median: convex {med(opt-lb):.3f} chord {med(opt-lc):.3f} combo {med(opt-best):.3f}; convex tighter {(lb>lc).sum()}/{S}; frac coords med {np.median(((x>1e-4)&(x<1-1e-4)).sum(1))}")
    print("  hit opt / median,max regret:",{k:(int((v<=opt+1e-10).sum()),round(med(v-opt),3),round(float(((v-opt)/den).max()),2)) for k,v in res.items()},"| opt uses <K:",int((X[E.argmin(1)].sum(1)<K).sum()))
for sig in (.1,.4,1.0): run("KL,high=exact",12,4,6,sig,0)
run("KL,high noisy",12,4,6,.4,.5)
run("LABEL",12,4,6,.4,0,True)
run("LABEL noisy",12,4,60,.4,.3,True)
run("T=1",12,4,1,.4,0); run("T=1,K=1",12,1,1,.4,0); run("K=1",12,1,6,.4,0); run("T=100",12,4,100,.4,0); run("K=n loose budget",12,12,6,.4,.5)
run("n14K7",14,7,30,.1,0)
# convexity midpoint test with labels/p + concavity in continuous multiplicative relax
c,d,p=inst(400,12,6,1.,.5,True,9); r=np.random.default_rng(1);x,y=r.random((2,400,12)); 
print("\nlabel midpoint convexity violations",(F(c,d,p,(x+y)/2)>(F(c,d,p,x)+F(c,d,p,y))/2+1e-12).sum())
# population
n,K,S,P=12,4,80,3000
c,d,p=inst(S,n,P,.4,0,False,5); X=allsub(n,K); Ep=np.concatenate([enum(c[s:s+1],d[s:s+1],p[s:s+1],X) for s in range(S)])
for T in (6,60,600):
    a=(c[:,:T],d[:,:T],p[:,:T]); _,_,lb=solve(*a,K); e=enum(*a,X); po=Ep.min(1)
    j=e.argmin(1); print(f"calib T={T}: LB_cal > opt_population in {(lb>po).sum()}/{S}; mean LB {lb.mean():.4f} mean cal-opt {e.min(1).mean():.4f} pop-opt {po.mean():.4f}; cal-opt set is pop-opt {(Ep[range(S),j]<=po+1e-12).sum()}")
print("sec",time.time()-t0,"MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
