import numpy as np, json, time
from sklearn.datasets import load_digits
from scipy.stats import beta
T0=time.time(); X0,y=load_digits(return_X_y=True); X0=np.minimum(X0,15); Y=np.eye(10)[y]
KS=[4,8,12,16,20,24,28,32,40,48,56,64]; TH=[.02,.05,.1,.15,.2,.25,.3,.4,.5,.6,.8]; R=.03; D=.05
def orden(X,Y):
    Z=X-X.mean(0); W=Y-Y.mean(0); o=[]; v0=(Z**2).sum(0)+1e-9
    for _ in range(64):
        v=(Z**2).sum(0); g=((Z.T@W)**2).sum(1)/(v+1e-3*v0+1e-6); g[v<1e-6*v0.max()]=-1; g[o]=-2; j=int(g.argmax()); o.append(j)
        if v[j]>1e-6*v0.max():
            z=Z[:,j]/np.sqrt(v[j]); Z=Z-np.outer(z,z@Z); W=W-np.outer(z,z@W)
    return o
def ub(k,n,d): return beta.ppf(1-d,k+1,n-k)
out=open('/dev/null','w')
for s in range(1):
    p=np.random.default_rng(100+s).permutation(len(y)); tr,ca,ex=p[:600],p[600:1200],p[1200:]
    G={}
    for L,o in ((0,list(range(64))),(1,orden(X0[tr],Y[tr]))):
        for b in (1,2,3,4):
            q=np.floor(X0/2**(4-b)); q=q/(2**b-1)
            for i,k in enumerate(KS):
                Z=np.c_[q[:,o[:k]],np.ones(len(y))]; T=Z[tr]; sc=Z@np.linalg.solve(T.T@T+.5*np.eye(k+1),T.T@Y[tr])
                u=np.sort(sc,1); G[L,b,i]=(sc.argmax(1),u[:,-1]-u[:,-2])
    ref=G[0,4,11][0]==y
    def corre(L,b,i,t,I):             # tope KS[i]; para antes si el margen llega a t
        pr=G[L,b,i][0][I].copy(); n=np.full(len(I),KS[i])
        if t is not None:
            for j in range(i-1,-1,-1):
                h=G[L,b,j][1][I]>=t; pr[h]=G[L,b,j][0][I][h]; n[h]=KS[j]
        return n, ref[I]&(pr!=y[I])
    for a in (0,4,16):
        el={}; res={}
        for m in range(8):
            L,Bq,P=m>>2&1,m>>1&1,m&1
            C=[(b,i,t) for b in ((1,2,3,4) if Bq else (4,)) for i in (range(12) if L else (11,)) for t in ([None]+TH if P else (None,))]
            best=None
            for b,i,t in C:
                n,f=corre(L,b,i,t,ca); c=n.mean()*(a+b+(t is not None))/(64*(a+4)); c1=1.0
                ok=ub(int(f.sum()),len(ca),D/len(C))<=R
                if ok and (best is None or c<best[0]): best=(c,b,i,t)
            if best is None or best[0]>1: best=(1.,4,11,None); 
            _,b,i,t=best; n,f=corre(L,b,i,t,ex); k=f'{L}{Bq}{P}'; el[k]=(b,i,t)
            res[k]=(float(n.mean()*(a+b+(t is not None))/(64*(a+4))),float(f.mean()),b,KS[i],t,len(C))
        # apilar lo elegido por separado, sin reajustar
        b,i,t=el['010'][0],el['100'][1],el['001'][2]; n,f=corre(1,b,i,t,ex)
        ap=(float(n.mean()*(a+b+(t is not None))/(64*(a+4))),float(f.mean()))
        out.write(json.dumps(dict(s=s,a=a,res=res,apilado=ap,acierto_ref=float(ref[ex].mean())))+'\n'); out.flush()
print('fin',time.time()-T0)
print('todo finito', all(np.isfinite(v[1]).all() for v in G.values()))
for b,i,t in [el['101'],el['111']]:
    n=corre(1,b,i,t,ex)[0]; print('lecturas',n.mean(),'productos por clase, rehaciendo',np.mean([sum(k for k in KS if k<=m) for m in n]),'frente a 64')
