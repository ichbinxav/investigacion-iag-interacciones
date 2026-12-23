# cobertura del certificado con cota propia y sensibilidad HETEROGENEA (cada error con su propia deteccion), tandas desiguales
import numpy as np
from scipy.stats import beta
g=np.random.default_rng(777)
ub=lambda k,n,a:1. if k>=n else beta.ppf(1-a,k+1,n-k)
lb=lambda k,n,a:0. if k==0 else beta.ppf(a,k,n-k+1)
def cota(k,T,al,s):
    M=sum(m for m,_ in T);n=sum(a for _,a in T);f=min(a/m for m,a in T);p=min(1,max(ub(k,n,al),(k+1)/n));return max(0,min(M,int(np.floor(n*p/(f*s)+1e-9))-k)) if s>0 else M
R=4000;T=[(360,60)]*5
for tasa in(.005,.01,.02,.05,.1):
  for nombre,ba in(('homogenea .9',None),('mezcla media .9',(4.5,.5)),('mezcla media .58',(.58,.42))):
    f=0;mem={}
    for _ in range(R):
        k=0;E=0;S=[]
        for M,a in T:
            e=int(tasa*M);E+=e;x=g.hypergeometric(e,M-e,a);k+=(g.random(x)<(.9 if ba is None else g.beta(*ba,x))).sum()
        s=g.binomial(60,.9 if ba is None else ba[0]/sum(ba))
        if (k,s) not in mem:mem[k,s]=cota(k,T,.04,lb(s,60,.01))
        f+=mem[k,s]<E-k
    print(tasa,nombre,round(100*f/R,2),'% fallos')
