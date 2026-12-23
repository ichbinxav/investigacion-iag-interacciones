"""Piloto propuesto: cuentas exactas y ensayo entero. Solo mitad de desarrollo; planifica, no confirma."""
import hashlib, itertools, json, numpy as np
from scipy import stats
R={}
def guarda(k,v): R[k]=v; json.dump(R,open('piloto.json','w'),indent=1,ensure_ascii=False); print(k,json.dumps(v,ensure_ascii=False),flush=True)
def gana(v): return max(dict.fromkeys(v),key=lambda c:(v.count(c),-v.index(c)))
def tandas(v,a):                    # lee a; si son unánimes para; si no, lee todo
    return (a,v[0]) if len(set(v[:a]))==1 else (len(v),gana(v))
# comprobación: 2+1 y 3+2 nunca cambian el resultado; 2+3 sí puede
guarda('enumeracion',{f'{a}+{K-a}':sum(tandas(v,a)[1]!=gana(v) for v in itertools.product(range(4),repeat=K)) for K,a in((3,2),(5,3),(5,2),(7,4))})
z=np.load('../../datos/votos.npz'); V=np.split(z['voto'],np.cumsum(z['n'])[:-1])
D=[i for i in range(10000) if int(hashlib.sha256(f'nucleo-comun-20261223-img:{i}'.encode()).hexdigest(),16)%2==0]
h=np.array([1-np.bincount(V[i]).max()/len(V[i]) for i in D])>=.2; B={}; W={}
for K,a in((3,2),(5,3),(5,2),(7,4),(7,3),(7,2)):
    A=[tuple(int(x) for x in V[i][:K]) for i in D]; t=[tandas(v,a) for v in A]
    c=np.array([x for x,_ in t]); y=np.array([g!=gana(v) for (_,g),v in zip(t,A)]); W[K,a]=c,y
    B[f'{a}+{K-a}']=dict(votos=round(c.mean(),3),desv=round(c.std(),3),ahorro=round(1-c.mean()/K,4),fallos=int(y.sum()),discrepa=round(y.mean(),5),ahorro_dif=round(1-c[h].mean()/K,3),fallos_dif=int(y[h].sum()),n_dif=int(h.sum()))
guarda('tandas',B)
# --- cuentas exactas del piloto
N,d=1200,.01; c=max(k for k in range(50) if stats.binom.cdf(k,N,d)<=.05)
guarda('sombra',dict(N=N,maximo=c,certifica_por_tasa={p:round(float(stats.binom.cdf(c,N,p)),4) for p in(.001,.00155,.0025,.004,.005,.01,.0193,.0344)}, cota_con={k:round(float(stats.beta.ppf(.95,k+1,N-k)),5) for k in(0,1,2,4,6,7)}))
aud={}
for n in(120,300,600):
    k=min(k for k in range(60) if stats.binom.sf(k-1,n,d)<=.05)
    aud[n]=dict(para_con=k,salta={p:round(float(stats.binom.sf(k-1,n,p)),3) for p in(.0025,.01,.02,.0344,.05,.1)},mediana_auditados={p:int(stats.nbinom.ppf(.5,k,p)+k) for p in(.0344,.05,.1)})
guarda('vivo_alarma',aud)
# --- ensayo entero
g=np.random.default_rng(20261223); P,L,q,g0=12,100,.25,.20; S=np.array(list(itertools.product((-1,1),repeat=P)),dtype=np.int8)
def ensayo(cv,y,over,tau,rep=1500,K=5,a=2):
    n=len(cv); o=dict(calidad=0,dinero_sorteo=0,dinero_t=0,vivo=0,todo=0); net=[]
    for _ in range(rep):
        cal=y[g.integers(0,n,N)].sum()<=c
        i=g.integers(0,n,(P,L)); au=g.random((P,L))<q; par=cv[i]==a
        M=(cv[i]+(K-a)*(au&par)).mean(1)/K+over+g.normal(0,tau/2**.5,P); A=1+g.normal(0,tau/2**.5,P)
        viv=(y[i]&au).sum()<7; x=(1-g0)*A-M                      # >0: ahorra más de g0
        p=((S@x)>=x.sum()-1e-12).mean(); t=x.mean()/(x.std(ddof=1)/P**.5)>stats.t.ppf(.95,P-1)
        din=p<=.05; o['calidad']+=cal; o['dinero_sorteo']+=din; o['dinero_t']+=t; o['vivo']+=viv; o['todo']+=cal&din&viv; net.append(1-M.sum()/A.sum())
    return {k:round(v/rep,4) for k,v in o.items()}|dict(neto_medio=round(float(np.mean(net)),4))
cv,y=W[5,2]; base=1-(cv.mean()+3*q*(cv==2).mean())/5; E={}
for nom,ar in dict(banco=(cv,y,.10,.2),banco_ruidoso=(cv,y,.10,.3),sin_ahorro_limite=(cv,y,base-g0,.2),dificiles=(cv[h],y[h],.10,.2)).items(): E[nom]=ensayo(*ar); guarda('ensayo',E)
y1=g.permutation(np.arange(len(y))<round(.01*len(y)))&True; E['fallos_en_el_limite']=ensayo(cv,y1,.10,.2); guarda('ensayo',E)
guarda('neto_antes_de_gestion',dict(q0=round(1-cv.mean()/5,4),q10=round(1-(cv.mean()+.3*(cv==2).mean())/5,4),q25=round(base,4)))
