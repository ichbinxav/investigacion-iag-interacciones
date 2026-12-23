import sys,itertools,numpy as np
from scipy.optimize import linprog
g=np.random.default_rng(5); n,K,T=12,4,6; C=np.array(list(itertools.combinations(range(n),K))); X=np.zeros((495,n)); X[np.arange(495)[:,None],C]=1
sm=lambda z:np.exp(z-np.logaddexp.reduce(z,-1)[...,None]); r=[]
for s in range(80):
    o=g.normal(0,2,(T,n)); c=o+g.normal(0,.7,(T,n)); d=o-c; p=sm(o); H=(p*np.log(p)).sum(1).mean(); f=lambda x:H+(np.logaddexp.reduce(c+x*d,-1)-((p*(c+x*d)).sum(-1))).mean(-1)
    F=np.array([f(x) for x in X]); op=F.min(); gi=(p*(1-p)*(c-o)**2).mean(0); xi=np.zeros(n); xi[np.argsort(-gi)[:K]]=1
    x=xi.copy(); lb=-9; best=f(xi)
    for k in range(3000):
        gr=((sm(c+x*d)-p)*d).mean(0); v=np.zeros(n); v[np.argsort(gr)[:K]]=1; lb=max(lb,f(x)-gr@(x-v)); best=min(best,f(v)); x=x+2/(k+2)*(v-x)
    rd=np.zeros(n); rd[np.argsort(-x)[:K]]=1; best=min(best,f(rd))
    lc=np.logaddexp.reduce(c,1); q=np.exp(c-lc[:,None]); u=q*np.expm1(d); a=np.sort(u,1); A,B=a[:,:K].sum(1),a[:,-K:].sum(1); m=(np.log1p(B)-np.log1p(A))/(B-A); co=(m[:,None]*u-p*d).mean(0); v=np.argsort(co)[:K]; chord=f(np.zeros(n))+(np.log1p(A)-m*A).mean()+co[v].sum()
    # intercambios desde el redondeo
    cur=rd if f(rd)<f(xi) else xi; fc=f(cur)
    while 1:
        cand=[(f(cur-np.eye(n)[i]+np.eye(n)[j]),i,j) for i in np.flatnonzero(cur) for j in np.flatnonzero(cur==0)]; b=min(cand)
        if b[0]>=fc-1e-13: break
        cur=cur-np.eye(n)[b[1]]+np.eye(n)[b[2]]; fc=b[0]
    r.append((op,f(xi),best,fc,lb,chord))
r=np.array(r); op=r[:,0]; ok=lambda k:int((r[:,k]<op+1e-10).sum()); print('optimo: individual',ok(1),'convexa redondeada',ok(2),'convexa+intercambios',ok(3),'de 80')
print('cotas validas: convexa',int((r[:,4]<=op+1e-9).sum()),'recta',int((r[:,5]<=op+1e-9).sum())); print('brecha media hasta el optimo: convexa %.4f recta %.4f | optimo medio %.4f | convexa mejor en %d'%((op-r[:,4]).mean(),(op-r[:,5]).mean(),op.mean(),(r[:,4]>r[:,5]).sum())); print('exceso individual %.4f redondeada %.4f'%((r[:,1]-op).mean(),(r[:,2]-op).mean()))
