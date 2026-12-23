import numpy as np, json, time, sys, warnings
warnings.filterwarnings('ignore',message='.*matmul')   # avisos espurios de Accelerate; abajo se comprueba que todo es finito
from sklearn.datasets import load_digits
K=10; rng=np.random.default_rng(0); T0=time.time(); SAL={}
def d2(Q,X): return np.maximum((Q*Q).sum(1)[:,None]+(X*X).sum(1)[None]-2*Q@X.T,0)
def datos(nom):
    if nom=='digitos':
        X=load_digits().data.astype(float); X=X[rng.permutation(len(X))]; return X[:1197],X[1197:1497],X[1497:],X[1497:]+rng.normal(0,4,(300,64))
    d,n=128,6000
    if nom=='isotropo': f=lambda m,s=1:rng.normal(0,s,(m,d)); return f(n),f(300),f(300),f(300,1.5)
    R=np.linalg.qr(rng.normal(size=(d,d)))[0]; s=np.arange(1,d+1)**-.7; C=rng.normal(size=(200,d))*s
    f=lambda m,r=.6:(C[rng.integers(200,size=m)]+r*rng.normal(size=(m,d))*s)@R
    return f(n),f(300),f(300),f(300,1.2)
def topk(D): return np.argpartition(D,K-1,axis=1)[:,:K]
def recall(A,B): return np.mean([len(set(a)&set(b))/K for a,b in zip(A,B)])
def cascada(X,Q,V,niv,int8,siembra=False,conmin=False):
    """prefijo en base PCA + norma del resto; niveles acumulados; ultimo escalon = vector original exacto"""
    n,d=X.shape; mu=X.mean(0); Xp=(X-mu)@V; Qp=(Q-mu)@V; by=1 if int8 else 4
    if int8:
        lo=Xp.min(0); st=np.maximum((Xp.max(0)-lo)/255,1e-12); Xh=lo+st*np.round((Xp-lo)/st)
    else: Xh=Xp
    LB=[];UB=[];c=[]; ac=0
    for i,l in enumerate(niv):
        E=np.sqrt(((Xh[:,:l]-Xp[:,:l])**2).sum(1)).max()+1e-9
        A=np.sqrt(d2(Qp[:,:l],Xh[:,:l])); rx=np.sqrt((Xp[:,l:]**2).sum(1))[None]; rq=np.sqrt((Qp[:,l:]**2).sum(1))[:,None]
        LB.append(np.maximum(A-E,0)**2+(rq-rx)**2-1e-7); UB.append((A+E)**2+(rq+rx)**2+1e-7)
        ac+=by*(l-(niv[i-1] if i else 0))+(4 if l<d else 0); c.append(ac)
    D=d2(Q,X)
    if int8 or niv[-1]<d: LB.append(D);UB.append(D);c.append(ac+4*d)
    c=np.array(c,float); LB=np.array(LB);UB=np.array(UB)
    LB=np.maximum.accumulate(LB);UB=np.minimum.accumulate(UB); LB[-1]=D;UB[-1]=D; assert np.isfinite(LB).all() and np.isfinite(UB).all()
    res=[];coste=[];minimo=[]
    for q in range(len(Q)):
        vivo=np.arange(n); ub=UB[0,q].copy(); cq=n*c[0]
        for l in range(len(c)):
            if l: 
                cq+=(len(vivo)-(len(np.intersect1d(vivo,sem)) if siembra else 0))*(c[l]-c[l-1]); ub[vivo]=np.minimum(ub[vivo],UB[l,q,vivo])
            if l==0 and siembra:
                sem=np.argsort(LB[0,q]+UB[0,q])[:K]; ub[sem]=D[q,sem]; cq+=K*(c[-1]-c[0])
            t=np.partition(ub,K-1)[K-1]; vivo=vivo[LB[l,q,vivo]<=t]
            if len(vivo)<=K: break
        res.append(vivo if len(vivo)==K else vivo[np.argsort(D[q,vivo])[:K]]); coste.append(cq)
        # certificado minimo de esta familia: umbral comun t en [d_k,d_k+1]
        if not conmin: continue
        o=np.argsort(D[q])[:K+1]; S=np.zeros(n,bool); S[o[:K]]=1; best=np.inf
        a,b=D[q,o[K-1]],D[q,o[K]]; u=UB[:,q,o[:K]].ravel()
        for t in np.unique(np.r_[a,u[(u>=a)&(u<=b)]]):     # el optimo esta en uno de estos
            ok=np.where(S,UB[:,q]<=t,LB[:,q]>=t); ok[-1]=True; best=min(best,c[ok.argmax(0)].sum())
        minimo.append(best)
    return res,np.array(coste),np.array(minimo)
def unbit(X,Q):
    n,d=X.shape; mu=X.mean(0); R=np.linalg.qr(np.random.default_rng(1).normal(size=(d,d)))[0]
    A=(X-mu)@R; B=(Q-mu)@R; na=np.sqrt((A*A).sum(1)); nb=np.sqrt((B*B).sum(1)); O=np.sign(A)+(A==0); O/=np.sqrt(d)
    al=(A*O).sum(1)/na; p=B@O.T; est=p/al                       # <q, x/|x|>
    des=na**2+nb[:,None]**2-2*na*est
    err=2*na*np.sqrt(np.maximum(nb[:,None]**2-p**2,0))*np.sqrt(np.maximum(1-al**2,0))/al
    return des,err
def reord(cod,X,Q,T,R): 
    c=np.argsort(cod,1)[:,:R]; D=d2(Q,X); return [a[np.argsort(D[i,a])[:K]] for i,a in enumerate(c)]
def ajusta(codA,codE,X,QA,QE,TA,TE,base):
    for R in [10,12,15,20,30,40,60,80,120,160,240,400,800,1600,3200]:
        if recall(reord(codA,X,QA,TA,min(R,len(X))),TA)>=.99: break
    return dict(R=R,bytes=len(X)*base+min(R,len(X))*4*X.shape[1],recall=recall(reord(codE,X,QE,TE,R),TE))
def kmeans(X,m):
    C=X[rng.choice(len(X),m,replace=False)].copy()
    for _ in range(8):
        a=d2(X,C).argmin(1)
        for j in range(m):
            if (a==j).any(): C[j]=X[a==j].mean(0)
    return C,d2(X,C).argmin(1)
def listas(X,Qs,m):
    C,a=kmeans(X,m); L=[np.where(a==j)[0] for j in range(m)]; tam=np.array([len(l) for l in L]); CC=np.sqrt(d2(C,C))+1e-12
    def curva(Q):
        G=d2(Q,C); D=d2(Q,X); T=topk(D); sal=[]
        for q in range(len(Q)):
            o=np.argsort(G[q]); f=o[0]; h=(G[q,o]-G[q,f])/(2*CC[o,f]); h[0]=0
            suf=np.minimum.accumulate(h[::-1])[::-1]            # cota de todas las listas que faltan
            acum=np.cumsum(tam[o]); mejores=np.empty(0); rec=[];dk=[]; dT=np.sort(D[q,T[q]])[-1]
            for j in o:
                mejores=np.sort(np.r_[mejores,D[q,L[j]]])[:K]
                dk.append(np.sqrt(mejores[-1]) if len(mejores)==K else np.inf); rec.append((mejores<=dT*(1+1e-12)).sum()/K)
            sig=np.r_[suf[1:],np.inf]
            sal.append((np.array(rec),acum,sig/np.array(dk),np.r_[np.sqrt(G[q,o][1:]/max(G[q,o][0],1e-12)),np.inf]))
        return sal
    cs=[curva(Q) for Q in Qs]
    def aplica(c,regla,lam):
        r=[];v=[]
        for rec,ac,raz,cen in c:
            s={'fijo':min(int(lam)-1,len(ac)-1),'centro':(cen>lam).argmax(),'cota':(raz>=lam).argmax()}[regla]
            r.append(rec[s]);v.append(ac[s])
        return np.array(r),np.array(v)
    rej={'fijo':range(1,m+1),'centro':np.linspace(1,4,121),'cota':np.linspace(0,1,101)}; out={}
    for g,rj in rej.items():
        for lam in rj:
            r,v=aplica(cs[0],g,lam)
            if ((1-r).sum()+1)/(len(r)+1)<=.01: break
        out[g]=dict(lam=float(lam),**{z:dict(recall=float(aplica(c,g,lam)[0].mean()),frac=float(aplica(c,g,lam)[1].mean()/len(X))) for z,c in [('examen',cs[1]),('cambio',cs[2])]})
    out['exacto']={z:dict(recall=float(aplica(c,'cota',1.)[0].mean()),frac=float(aplica(c,'cota',1.)[1].mean()/len(X))) for z,c in [('examen',cs[1]),('cambio',cs[2])]}
    return out
if __name__=='__main__':
    for nom in sys.argv[1:]:
        X,QA,QE,QC=datos(nom); n,d=X.shape; TA,TE=topk(d2(QA,X)),topk(d2(QE,X)); V=np.linalg.svd(np.cov(X.T))[0]
        r=dict(n=n,d=d,plano=4*d*n)
        niv=[l for l in [8,16,32,64,128] if l<=d]
        for et,i8 in [('cascada_int8',1),('cascada_f32',0)]:
            mej=None                                            # primer nivel elegido SOLO con ajuste
            for s in range(len(niv)):
                for sb in (False,True):
                    c=cascada(X,QA[:40],V,niv[s:],i8,sb)[1].mean()
                    if mej is None or c<mej[0]: mej=(c,s,sb)
            for z,Q in [('examen',QE),('cambio',QC)]:
                S,c,mi=cascada(X,Q,V,niv[mej[1]:],i8,mej[2],True); T=topk(d2(Q,X)); D=d2(Q,X)
                fal=sum(not np.allclose(np.sort(D[i,a]),np.sort(D[i,b])) for i,(a,b) in enumerate(zip(S,T)))
                r[et+'_'+z]=dict(niveles=niv[mej[1]:],siembra=mej[2],fallos=fal,bytes=c.mean(),p95=np.quantile(c,.95),minimo=mi.mean())
        lo=X.min(0);st=np.maximum((X.max(0)-lo)/255,1e-12);X8=lo+st*np.round((X-lo)/st)
        r['int8_reord']=ajusta(d2(QA,X8),d2(QE,X8),X,QA,QE,TA,TE,d)
        a,_=unbit(X,QA);b,err=unbit(X,QE); r['1bit_reord']=ajusta(a,b,X,QA,QE,TA,TE,d/8+8)
        mu=X.mean(0);P=lambda Z,l:(Z-mu)@V[:,:l]; lo=P(X,d).min(0);st=np.maximum((P(X,d).max(0)-lo)/255,1e-12);Xq=lo+st*np.round((P(X,d)-lo)/st)
        def pc(Q,l):                                            # prefijo PCA int8 + energia del resto (estimador, sin certificado)
            return d2(P(Q,l),Xq[:,:l])+((P(X,d)[:,l:]**2).sum(1))[None]
        op=[dict(l=l,**ajusta(pc(QA,l),pc(QE,l),X,QA,QE,TA,TE,l+(4 if l<d else 0))) for l in niv]
        r['pca_int8_reord']=min(op,key=lambda z:z['bytes'])
        t=np.partition(b+err,K-1,1)[:,K-1:K]; r['1bit_determinista_supervivientes']=float((b-err<=t).sum(1).mean())
        r['listas']=listas(X,[QA,QE,QC],32 if nom=='digitos' else 64)
        SAL[nom]=r; json.dump(SAL,open(f'res_{nom}.json','w'),indent=1,default=float); print(nom,json.dumps(r,default=float),round(time.time()-T0,1),flush=True)
