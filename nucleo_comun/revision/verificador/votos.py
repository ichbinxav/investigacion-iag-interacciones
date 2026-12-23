"""Votos: V1, V2 y la regla del núcleo con código propio (no importa nada del proyecto)."""
import numpy as np, hashlib, random, os, json, collections
from scipy.stats import beta
NC=os.path.abspath('../..'); z=np.load(NC+'/datos/votos.npz'); fin=np.cumsum(z['n']); V=[z['voto'][a:b].astype(int) for a,b in zip(np.r_[0,fin[:-1]],fin)]
h=[int(hashlib.sha256(f'nucleo-comun-20261223-img:{i}'.encode()).hexdigest(),16)&1 for i in range(10000)]
D=[i for i in range(10000) if h[i]==0]; E=[i for i in range(10000) if h[i]==1]
cp=lambda k,n,d=.05: float(beta.ppf(1-d,k+1,n-k))
def tope(n,r,d):
    k=-1
    while cp(k+1,n,d)<=r: k+=1
    return k
def regla(i,a,b):                                  # a = ventaja si nadie discrepa, b = si alguien discrepa
    v=V[i]; c=collections.Counter(); T=collections.Counter(v.tolist()); mx=max(T.values())
    for t,k in enumerate(v,1):
        c[int(k)]+=1; o=[x for _,x in c.most_common(2)]+[0]
        if o[0]-o[1]>=(a if len(c)==1 else b) or t==len(v): break
    m=max(c.values()); lid=min(k for k in c if c[k]==m); return t,int(T[lid]<mx)
med=lambda X,a,b: np.array([regla(i,a,b) for i in X],float)
out=dict(dev=len(D),exa=len(E)); R={}
for n,(a,b) in dict(nucleo_3=(3,3),V1_2_3=(2,3),regla_2_2=(2,2)).items():
    d,e=med(D,a,b),med(E,a,b); R[n]=(d,e); f=int(e[:,1].sum()); out[n]=dict(dev=(d[:,0].mean(),int(d[:,1].sum())),exa=(e[:,0].mean(),f),cp95=cp(f,len(E)),cp_6metodos=cp(f,len(E),.05/6))
rng=np.random.default_rng(99); i=rng.integers(0,len(E),(2000,len(E))); q=R['V1_2_3'][1][:,0][i].sum(1)/R['nucleo_3'][1][:,0][i].sum(1); out['V1/nucleo']=[R['V1_2_3'][1][:,0].sum()/R['nucleo_3'][1][:,0].sum(),*np.quantile(q,[.025,.975])]
out['topes_5145']={k:tope(5145,.01,.05/k) for k in (1,15,30,45,60,90)}
# presupuesto del núcleo: 40 particiones del 45 %, delta/3
pos={c:j for j,c in enumerate(D)}; F={ab:med(D,*ab) for ab in ((5,5),(4,4),(3,3),(2,5),(2,4),(2,3),(2,2))}
for nom,o in (('una',[(5,5),(4,4),(3,3),(2,2)]),('dos',[(5,5),(4,4),(3,3),(2,5),(2,4),(2,3),(2,2)])):
    el=collections.Counter(); c=[]
    for s in range(40):
        X=list(D); random.Random(s).shuffle(X); j=[pos[x] for x in X[int(.55*len(X)):]]; ok=None
        for ab in o:
            if cp(int(F[ab][j,1].sum()),len(j),.05/3)>.01: break
            ok=ab
        el[str(ok)]+=1; c.append(F[ok][:,0].mean() if ok else 51.4)
    out['mismo_presupuesto_'+nom]=dict(el),float(np.mean(c))
# V2 desde cero: prototipos de entrenamiento encogidos (15) a la confusión; varias particiones
Dn=np.array(D); L=40
def tab(X): return np.array([np.bincount(V[i],minlength=10) for i in X],float)
Tt=tab(range(10000)); gana=Tt==Tt.max(1,keepdims=True)
def post(tr,X):
    C=Tt[tr]; w=C.argmax(1); M=np.stack([C[w==k].sum(0) for k in range(10)])+1; M/=M.sum(1,keepdims=True); lp=np.log((C+15*M[w])/(C.sum(1,keepdims=True)+15))
    P=np.ones((len(X),L)); Fa=np.zeros((len(X),L)); c=np.zeros((len(X),10)); r=np.arange(len(X))
    for t in range(L):
        c[r,[V[i][t] for i in X]]+=1; s=c@lp.T; s=np.exp(s-s.max(1,keepdims=True)); q=np.stack([s[:,w==k].sum(1) for k in range(10)],1); q/=q.sum(1,keepdims=True); l=c.argmax(1); P[:,t]=1-q[r,l]; Fa[:,t]=~gana[X][r,l]
    return P,Fa
def para(P,Fa,u): s=P<=u; s[:,-1]=True; t=s.argmax(1); return t+1.,Fa[np.arange(len(t)),t]
TAU=[1e-4,3e-4,.001,.002,.003,.005,.007,.01,.013,.016,.02,.024,.028,.032,.036,.04]; out['V2']=[]; out['min_votos']=min(map(len,V))
for s in (777,1,2,3):
    p=np.random.default_rng(s).permutation(len(D)); k=int(.4*len(D)); tr,ca=Dn[p[:k]],Dn[p[k:]]; A=post(tr,ca); ok=None
    for u in TAU:
        g,f=para(*A,u)
        if cp(int(f.sum()),len(f),.025)>.01: break
        ok=u; cal=(int(f.sum()),len(f),cp(int(f.sum()),len(f),.025))
    g,f=para(*post(tr,np.array(E)),ok); out['V2'].append(dict(semilla=s,umbral=ok,cal=cal,exa=(g.mean(),int(f.sum())),cp95=cp(int(f.sum()),len(f)))); print(out['V2'][-1],flush=True)
json.dump(out,open('votos.json','w'),indent=1,default=float); print(json.dumps(out,default=float,indent=0))
