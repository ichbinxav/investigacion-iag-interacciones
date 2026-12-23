import json,itertools
import numpy as np
from math import lgamma,log,log2,ceil,comb
from scipy.optimize import linprog
R={}
def guarda(k,v):
    R[k]=v; json.dump(R,open('resultados.json','w'),indent=1); print(k,v,flush=True)
def kt(c):                       # bits de un codigo adaptativo (Dirichlet 1/2) para recuentos c
    c=np.asarray(c,float);k=len(c);n=c.sum()
    return -(lgamma(k/2)-k*lgamma(.5)+sum(lgamma(x+.5) for x in c)-lgamma(n+k/2))/log(2)
def l2sum(N,M,a=1):              # log2 sum_{i<=M} C(N,i) a^i
    t=0
    for i in range(min(N,int(M))+1): t+=comb(N,i)*a**i
    return log2(t)
def perc(Q,y,ok=None):           # emisor binario; devuelve avisos
    w=np.zeros(Q.shape[1]);f=np.zeros(len(y),int);H=[]
    for i,q in enumerate(Q):
        p=1 if w@q>=0 else -1
        if p!=y[i] and (ok is None or ok[i]): f[i]=1;w=w+y[i]*q
    return f,w
def deco(Q,f):
    w=np.zeros(Q.shape[1]);o=[]
    for q,b in zip(Q,f):
        p=1 if w@q>=0 else -1
        if b: p=-p;w=w+p*q
        o.append(p)
    return np.array(o)
r=np.random.default_rng(1)
# A
mal=0;peor=0
for _ in range(400):
    d=r.integers(2,20);N=r.integers(5,80);g=r.uniform(.05,.5)
    w=r.normal(size=d);w/=np.linalg.norm(w);Q=r.normal(size=(N,d));Q/=np.linalg.norm(Q,axis=1)[:,None]
    s=Q@w;y=np.where(s>=0,1,-1);ok=abs(s)>=g
    f,_w=perc(Q,y,ok);o=deco(Q,f)
    mal+= (o[ok]!=y[ok]).any() or f.sum()>1/g**2+1e-9; peor=max(peor,f.sum()*g*g)
inf=[]
for N,k in ((6,1),(6,2),(7,3)):
    g=1/(1+2*k**.5);u=(1/(1+2*k**.5))**.5   # al. u=g/alpha
    # alpha*u=g, beta*v=2g, alpha^2+k beta^2=1, u^2+v^2=1
    al=g/u; v=(1-u*u)**.5; be=2*g/v
    Q=np.hstack([np.full((N,1),u),v*np.eye(N)]);L=set();mi=9
    for S in itertools.combinations(range(N),k):
        w=np.r_[-al,np.zeros(N)];w[[i+1 for i in S]]=be
        s=Q@w;mi=min(mi,abs(s).min());L.add(tuple(s>0));n2=w@w
    inf.append(dict(N=N,k=k,gamma=g,margen_min=mi,norma2=n2,conductas=len(L),esperadas=comb(N,k)))
guarda('A',dict(incumplimientos=int(mal),peor_errores_gamma2=float(peor),inferior=inf))
# B
c=dict(n=0,bits_cerrados=0,tau_igual_techo_lp=0,peor_tau_entre_lp=0)
while c['n']<300:
    A=r.random((12,8))<.3
    if not A.any(1).all(): continue
    t=next(k for k in range(1,9) if any(A[:,list(S)].any(1).all() for S in itertools.combinations(range(8),k)))
    z=linprog(-np.ones(12),A_ub=A.T.astype(float),b_ub=np.ones(8),method='highs');lp=-z.fun;cl=ceil(lp-1e-7)
    c['n']+=1;c['bits_cerrados']+=ceil(log2(cl))==ceil(log2(t));c['tau_igual_techo_lp']+=cl==t;c['peor_tau_entre_lp']=max(c['peor_tau_entre_lp'],t/lp)
guarda('B',c)
# multiclase
def percm(Q,y,K):
    W=np.zeros((K,Q.shape[1]));c=0;bits=0;f=np.zeros(len(y),int)
    for i,q in enumerate(Q):
        p=int(np.argmax(W@q))
        if p!=y[i]: f[i]=1;W[y[i]]+=q;W[p]-=q
    m=f.sum();return m,kt([m,len(y)-m])+m*log2(K-1) if K>2 else kt([m,len(y)-m])
def logis(Q,y,K,eta):
    W=np.zeros((K,Q.shape[1]));b=0
    for q,t in zip(Q,y):
        s=W@q;s-=s.max();p=np.exp(s);p/=p.sum();p=.999*p+.001/K
        b-=log2(p[t]);p[t]-=1;W-=eta*np.outer(p,q)
    return b
def cuant(W,Q,y,K):
    best=None
    for b in range(1,9):
        a=abs(W).max()
        if b==1: Z=np.where(W>=0,1,-1)
        else:
            m=2**(b-1)-1;best_e=None;Z=None
            for esc in (1,.7,.5,.35):
                z=np.clip(np.round(W/(a*esc)*m),-m,m);e=(dec(z,Q)!=y).sum()
                if best_e is None or e<best_e: best_e=e;Z=z
        e=int((dec(Z,Q)!=y).sum());_,n=np.unique(Z,return_counts=True);p=n/n.sum()
        t=-(n*np.log2(p)).sum()+32+kt([e,len(y)-e])+e*log2(max(K-1,1))
        if best is None or t<best[0]: best=(float(t),b,e)
    return best
def dec(W,Q): return (Q@W>=0).astype(int) if W.ndim==1 else np.argmax(Q@W.T,1)
ET=(.3,1,3,10,30,100)
# C sintetico: margen al menos g, resto al azar
C=[]
for d in (16,64,256,1024,4096):
    for N in (500,3000):
        if d*N>5e6: continue
        for sem in (0,1):
            q=np.random.default_rng(10*d+N+sem);g=.3
            w=q.normal(size=d);w/=np.linalg.norm(w);y=q.integers(0,2,N+500)
            X=q.normal(size=(N+500,d));X-=np.outer(X@w,w);X/=np.linalg.norm(X,axis=1)[:,None]
            Q=(2*y-1)[:,None]*g*w+(1-g*g)**.5*X
            f,wf=perc(Q[:N],2*y[:N]-1);m=int(f.sum())
            C.append(dict(d=d,N=N,errores=m,tope=int(1/g**2+1e-9),avisos=kt([m,N-m]),tope_bits=l2sum(N,1/g**2+1e-9),decisiones=kt(np.bincount(y[:N],minlength=2)),
              modelo=cuant(w,Q[:N],y[:N],2),fallo_futuro=float(((Q[N:]@wf>=0)!=y[N:]).mean()),cota_futuro=1/g**2/N))
guarda('C',C)
# D digitos
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
X,t=load_digits(return_X_y=True);p=np.random.default_rng(5).permutation(len(t));X=X[p];t=t[p]
mu=X[:600].mean(0);X=X-mu;X/=np.linalg.norm(X,axis=1)[:,None]
def casos(nom,tt,K):
    mod=LogisticRegression(C=10,max_iter=500,fit_intercept=False).fit(X[:600],tt[:600]);W=mod.coef_
    if K==2: W=W[0]
    aj=X[600:900];ex=X[900:];eta=min(ET,key=lambda e:logis(aj,dec(W,aj),K,e))
    for nn,Q in (('examen',ex),('examen x10 con ruido',None)):
        if Q is None:
            q=np.random.default_rng(3);Q=np.repeat(ex,10,0);Q=Q+q.normal(size=Q.shape)*.05;Q/=np.linalg.norm(Q,axis=1)[:,None];Q=Q[q.permutation(len(Q))]
        y=dec(W,Q);m,b=percm(Q,y,K) if K>2 else (lambda f:(int(f.sum()),kt([f.sum(),len(f)-f.sum()])))(perc(Q,2*y-1)[0])
        S=Q@(W.T);S=np.sort(S,1) if K>2 else S
        ma=(S[:,-1]-S[:,-2] if K>2 else abs(S))/np.linalg.norm(W)
        D=dict(caso=nom,consultas=nn,N=len(y),pesos=W.size,modelo_8bits=8*W.size,decisiones=kt(np.bincount(y,minlength=K)),perceptron_avisos=float(b),errores=int(m),
          logistica_en_linea=float(logis(Q,y,K,eta)),eta=eta,modelo_cuantizado_mas_correcciones=cuant(W,Q,y,K),margen_min=float(ma.min()),margen_mediana=float(np.median(ma)))
        if K==2:                 # doble certificado por conjunto de consultas
            cer=[]
            for g in (.1,.15,.2,.3):
                ok=ma>=g;f,_=perc(Q,2*y-1,ok);k,S0=0,[]
                Z=Q[:900].copy();re=(Z**2).sum(1);B=[]
                Rz=Z.copy()
                for j in range(64):
                    i=int(np.argmax(re));S0.append(i);v=Rz[i]/np.linalg.norm(Rz[i]);Rz=Rz-np.outer(Rz@v,v);re=(Rz**2).sum(1)
                    lm=np.linalg.eigvalsh(Z[S0]@Z[S0].T)[0]
                    if j+1<=lm/g**2: k=j+1
                    if lm<1e-9: break
                cer.append(dict(gamma=g,exigibles=int(ok.sum()),inferior_bits=k,superior_bits=l2sum(len(y),1/g**2+1e-9),usados=float(kt([f.sum(),len(f)-f.sum()])),errores=int(f.sum())))
            D['doble']=cer
        guarda('D '+nom+' '+nn,D)
casos('diez clases',t,10);casos('par o impar',t%2,2)
