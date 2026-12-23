"""Segundo ensayo, tras ver que 12 pares se quedaban cortos: 16 pares y auditoría de 20 casos fijos por lote. Solo desarrollo."""
import hashlib, itertools, json, numpy as np
from scipy import stats
R={}
def guarda(k,v): R[k]=v; json.dump(R,open('final.json','w'),indent=1,ensure_ascii=False); print(k,json.dumps(v,ensure_ascii=False),flush=True)
def gana(v): return max(dict.fromkeys(v),key=lambda c:(v.count(c),-v.index(c)))
def pares(ef,s,a=.05,b=.1):
    for n in range(4,3000):
        if 1-stats.nct.cdf(stats.t.ppf(1-a,n-1),n-1,ef/s*n**.5)>=1-b: return n
sd=lambda tau,g0: tau*((1+(1-g0)**2)/2)**.5
guarda('alarma_320',dict(para_con=(k:=min(k for k in range(60) if stats.binom.sf(k-1,320,.01)<=.05)),salta={p:round(float(stats.binom.sf(k-1,320,p)),3) for p in(.0025,.01,.02,.0344,.05,.1)}))
guarda('pares_modos',{f'{m} tau {t}':pares(e,sd(t,g)) for m,e,g in(('A neto .254 pide .10',.154,.10),('A neto .254 pide .20',.054,.20),('B neto .342 pide .20',.142,.20)) for t in(.1,.2,.3)})
z=np.load('../../datos/votos.npz'); V=np.split(z['voto'],np.cumsum(z['n'])[:-1])
D=[i for i in range(10000) if int(hashlib.sha256(f'nucleo-comun-20261223-img:{i}'.encode()).hexdigest(),16)%2==0]
h=np.array([1-np.bincount(V[i]).max()/len(V[i]) for i in D])>=.2; W={}
for a in(2,3):
    v=[tuple(int(x) for x in V[i][:5]) for i in D]; u=np.array([len(set(x[:a]))==1 for x in v]); W[a]=np.where(u,a,5),np.array([b and x[0]!=gana(x) for b,x in zip(u,v)])
g=np.random.default_rng(777); P,L,Q=16,100,20; S=np.array(list(itertools.product((-1.,1.),repeat=P)))
def ensayo(a,sel,over,tau,g0,aud,rep=1000,y=None):
    cv=W[a][0][sel]; y=W[a][1][sel] if y is None else y; n=len(cv); o=dict(calidad=0,dinero=0,dinero_t=0,vivo=0,todo=0); net=[]
    for _ in range(rep):
        cal=(not aud) or y[g.integers(0,n,1200)].sum()<=6
        i=g.integers(0,n,(P,L)); au=np.zeros((P,L),bool); au[:,:Q if aud else 0]=True
        M=(cv[i]+(5-a)*(au&(cv[i]==a))).mean(1)/5+over+g.normal(0,tau/2**.5,P); A=1+g.normal(0,tau/2**.5,P)
        viv=(y[i]&au).sum()<k; x=(1-g0)*A-M
        with np.errstate(all='ignore'): s=S@x
        assert np.isfinite(s).all()
        din=(s>=x.sum()-1e-9).mean()<=.05; t=x.mean()/(x.std(ddof=1)/P**.5)>stats.t.ppf(.95,P-1)
        o['calidad']+=cal; o['dinero']+=din; o['dinero_t']+=t; o['vivo']+=viv; o['todo']+=cal&din&viv; net.append(1-M.sum()/A.sum())
    return {q:round(float(v/rep),3) for q,v in o.items()}|dict(neto=round(float(np.mean(net)),3))
T=np.ones(len(D),bool); n3=1-W[3][0].mean()/5; n2=1-(W[2][0].mean()+.2*3*(W[2][0]==2).mean())/5; guarda('neto_sin_gestion',dict(A=round(n3,4),B=round(n2,4)))
y1=g.permutation(len(D))<round(.01*len(D)); E={}
for nom,ar,kw in(('A banco',(3,T,.10,.2,.10,False),{}),('A ruido .3',(3,T,.10,.3,.10,False),{}),('A sin ahorro suficiente',(3,T,n3-.10,.2,.10,False),{}),('A dificiles',(3,h,.10,.2,.10,False),{}),
  ('B banco',(2,T,.10,.2,.20,True),{}),('B sin ahorro suficiente',(2,T,n2-.20,.2,.20,True),{}),('B dificiles',(2,h,.10,.2,.20,True),{}),('B fallos en el limite',(2,T,.10,.2,.20,True),dict(y=y1))):
    E[nom]=ensayo(*ar,**kw); guarda('ensayo',E)
