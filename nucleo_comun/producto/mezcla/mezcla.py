import numpy as np, itertools, json, time
from math import log, sqrt
from scipy.stats import norm
T0=time.time(); AL=.01; A=log((1-AL)/AL); MED=np.array([.5,.45,.4,.35]); BITS=[1,2,3,4,6,12]; NOPARAR=1.0
out=open('simulado.jsonl','w')
def pon(**d): out.write(json.dumps(d)+'\n'); out.flush()
def cuantiza(b):                      # cuantizador uniforme simétrico; paso que maximiza la información en m=0,5
    best=None
    for lim in ([0] if b==1 else np.linspace(1,4.5,36)):
        u=np.zeros(1) if b==1 else np.linspace(-lim,lim,2**b-1)
        k=info(u,.5)[0]
        if best is None or k>best[0]: best=(k,u)
    return best[1]
def info(u,m):                        # divergencia KL(+||-) y logaritmo de verosimilitud de cada celda
    e=np.r_[-np.inf,u,np.inf]
    def p(mu):                        # colas por el lado preciso
        a,b=e[:-1]-mu,e[1:]-mu
        return np.where(a>0,norm.sf(a)-norm.sf(b),norm.cdf(b)-norm.cdf(a))
    P,Q=np.maximum(p(m),1e-300),np.maximum(p(-m),1e-300); l=np.log(P/Q); return float((P*l).sum()),l
U={b:cuantiza(b) for b in BITS}; TAB={(b,j):info(U[b],MED[j]) for b in BITS for j in range(4)}
kl=(1-2*AL)*log((1-AL)/AL)
pon(tipo='info',eficiencia={b:TAB[b,0][0]/(2*MED[0]**2) for b in BITS},kl=kl)
def llr(L,b,theta,n,N,rng):           # trayectorias acumuladas; canal único o rueda de cuatro
    X=np.empty((N,n),dtype=np.float32)
    for t in range(n):
        j=0 if L else t%4
        X[:,t]=TAB[b,j][1][np.searchsorted(U[b],rng.standard_normal(N)+theta*MED[j])]
    return np.cumsum(X,1)
def fijo(L,b):
    S=llr(L,b,1,75,40000,np.random.default_rng(1)); f=(S<0).mean(0)+.5*(S==0).mean(0)
    return int(np.max(np.nonzero(f>AL)[0])+2)       # desde ahí ya no vuelve a pasar del 1 %
def seq(L,b,theta,thr=A,N=20000,sem=7,H=320):
    S=llr(L,b,theta,H,N,np.random.default_rng(sem)); h=np.abs(S)>=thr-1e-5; no=~h.any(1); t=np.where(no,H,h.argmax(1)+1)
    return t.mean(), float((S[np.arange(N),t-1]<0).mean()), float(no.mean())
FI={(L,b):fijo(L,b) for L in (0,1) for b in BITS}
EX={}
for (L,b),n in FI.items():
    S=llr(L,b,1,n,40000,np.random.default_rng(2))[:,-1]; EX[L,b]=float((S<0).mean()+.5*(S==0).mean())
    pon(tipo='fijo',L=L,b=b,n=n,fallo=EX[L,b])
SE={}
for L in (0,1):
    for b in BITS:
        for th in (0,1,2):
            SE[L,b,th]=seq(L,b,th); pon(tipo='parada',L=L,b=b,theta=th,n=SE[L,b,th][0],fallo=SE[L,b,th][1],sin_acabar=SE[L,b,th][2])
print('sim',time.time()-T0)
POB={'justos':{1:1},'faciles':{2:1},'ambiguos':{0:1},'mezcla':{1:.5,2:.3,0:.2}}
for a in (0,4,12,48):
    for pob,w in POB.items():
        def cf(L,b): return FI[L,b]*(a+b)
        def cs(L,b): return sum(p*SE[L,b,t][0] for t,p in w.items())*(a+b+NOPARAR)
        base=cf(0,12); r={'000':1.}; q={}
        for L,Bq,P in itertools.product((0,1),(0,1),(0,1)):
            f=cs if P else cf; bs=BITS if Bq else [12]; b=min(bs,key=lambda b:f(L,b)); r[f'{L}{Bq}{P}']=f(L,b)/base; q[f'{L}{Bq}{P}']=b
        lb=None
        if pob=='justos': lb=kl/max(TAB[b,j][0]/(a+b) for b in BITS for j in range(4))/base
        pon(tipo='coste',a=a,pob=pob,queda=r,bits=q,choque=r['111']/(r['100']*r['010']*r['001']),suelo=lb)
# apilar sin reajustar: n calculado con 12 bits y aplicado a b bits
for b in (1,2,3): 
    S=llr(1,b,1,FI[1,12],40000,np.random.default_rng(3))[:,-1]; pon(tipo='apilado',b=b,fallo=float((S<0).mean()+.5*(S==0).mean()))
# riesgo partido en tres
m,f,_=seq(1,3,1,thr=log((1-AL/3)/(AL/3))); pon(tipo='riesgo_partido',n=m,fallo=f,n_junto=SE[1,3,1][0])
print('fin',time.time()-T0)
