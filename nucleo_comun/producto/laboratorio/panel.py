"""Panel secuencial con load_diabetes (analítica real, sin escalar)."""
import json, numpy as np
from itertools import combinations
from scipy.stats import beta
from sklearn.datasets import load_diabetes
D=load_diabetes(scaled=False); A=D.data; y=D.target; nom=D.feature_names
c={k:A[:,i] for i,k in enumerate(nom)}; TC,LDL,HDL,TCH,LTG,GLU=[c[f's{i}'] for i in range(1,7)]
def r2(a,b): return 1-((a-b)**2).sum()/((a-a.mean())**2).sum()
print('LDL frente a Friedewald TC-HDL-TG/5: R2 %.3f'%r2(LDL,TC-HDL-np.exp(LTG)/5),' cociente frente a TC/HDL: R2 %.4f'%r2(TCH,TC/HDL))
red=dict(ldl=r2(LDL,TC-HDL-np.exp(LTG)/5),cociente=r2(TCH,TC/HDL))
F=A[:,:4]; M=np.c_[TC,HDL,LTG,GLU]; N=['TC','HDL','TG','GLU']
SUB=[s for k in range(5) for s in combinations(range(4),k)]
CAJA=np.array([[50,500],[5,150],[np.log(10),np.log(1000)],[20,600]],float)   # rangos supuestos, no de un fabricante
def cp(k,n): return 1. if k==n else beta.ppf(.95,k+1,n-k)
def fit(X,t): return np.linalg.lstsq(np.c_[np.ones(len(X)),X],t,rcond=None)[0]
def pred(w,X): return np.c_[np.ones(len(X)),X]@w
Z=np.r_[np.linspace(4,0,41)]
def uno(sem,riesgo=.05):
    r=np.random.default_rng(sem).permutation(442); a,b,e=r[:142],r[142:292],r[292:]
    w=fit(np.c_[F,M][a],y[a]); S=pred(w,np.c_[F,M]); t=np.quantile(S[a],.75); ref=S>=t
    P={};sd={}
    for s in SUB:
        X=np.c_[F,M[:,list(s)]]; v=fit(X[a],S[a]); P[s]=pred(v,X); sd[s]=np.sqrt(((P[s][a]-S[a])**2).sum()/max(1,142-X.shape[1]-1))
    # camino fijo (rival): mejor subconjunto de cada tamaño según ajuste, de 4 a 0
    cam=[min((s for s in SUB if len(s)==k),key=lambda s:sd[s]) for k in (4,3,2,1,0)]
    fijo=cam[0]
    for s in cam[1:]:
        if cp(int(((P[s]>=t)!=ref)[b].sum()),150)<=riesgo: fijo=s
        else: break
    # secuencial: añade la determinación que más reduce la duda; para si |pred-t|>z*sd
    orden=[()]
    while len(orden[-1])<4: orden.append(min((tuple(sorted(orden[-1]+(j,))) for j in range(4) if j not in orden[-1]),key=lambda s:sd[s]))
    def sec(z,I):
        n=np.full(442,4); d=ref.copy(); viv=np.ones(442,bool)
        for s in orden[:-1]:
            p=viv&(abs(P[s]-t)>z*sd[s]); n[p]=len(s); d[p]=(P[s]>=t)[p]; viv&=~p
        return n[I],(d!=ref)[I],d[I]
    zs=np.inf
    for z in Z:
        if cp(int(sec(z,b)[1].sum()),150)<=riesgo: zs=z
        else: break
    n,mal,dec=sec(zs,e)
    # exacto por paciente: puntuación dentro de la caja, con paradas en el mismo orden; y mínimo a posteriori
    def exacto(caja):
        W=w[5:]; lo=np.minimum(W*caja[:,0],W*caja[:,1]); hi=np.maximum(W*caja[:,0],W*caja[:,1]); T=t-w[0]-F[e]@w[1:5]; V=M[e]*W
        fuera=float(((M[e]<caja[:,0])|(M[e]>caja[:,1])).any(1).mean()); ns=[];mi=[]
        for i in range(len(e)):
            ok=lambda s:(sum(V[i,j] if j in s else lo[j] for j in range(4))>=T[i]) or (sum(V[i,j] if j in s else hi[j] for j in range(4))<T[i])
            ns.append(next((len(s) for s in orden if ok(s)),4)); mi.append(next((len(s) for s in SUB if ok(s)),4))
        return float(np.mean(ns)),float(np.mean(mi)),fuera
    caj2=np.c_[M[a].min(0),M[a].max(0)]
    real=y>=np.quantile(y[a],.75); ac=lambda d:float((d==real[e]).mean())
    return dict(fijo=[N[j] for j in fijo],n_fijo=len(fijo),mal_fijo=float(((P[fijo]>=t)!=ref)[e].mean()),n_sec=float(n.mean()),mal_sec=float(mal.mean()),z=float(zs),orden=[N[j] for s in range(1,5) for j in orden[s] if j not in orden[s-1]],dist=np.bincount(n,minlength=5).tolist(),
      exacto_amplio=exacto(CAJA),exacto_visto=exacto(caj2),ac_ref=ac(ref[e]),ac_sec=ac(dec),ac_fijo=ac((P[fijo]>=t)[e]),ac_sinlab=ac((P[()]>=t)[e]),ac_nadie=ac(np.zeros(150,bool)),mal_sinlab=float(((P[()]>=t)!=ref)[e].mean()))
R=[uno(s) for s in range(200)]
print(json.dumps(R[0]))
g=lambda k:np.array([x[k] for x in R])
f,s=g('n_fijo'),g('n_sec')
res=dict(redundancia=red,media={k:float(g(k).mean()) for k in ('n_fijo','mal_fijo','n_sec','mal_sec','ac_ref','ac_sec','ac_fijo','ac_sinlab','ac_nadie','mal_sinlab')},ahorro=float(1-s.mean()/f.mean()),gana=int((s<f).sum()),empata=int((s==f).sum()),pierde=int((s>f).sum()),
 p5_p95_sec=np.quantile(s,[.05,.95]).tolist(),reparto_fijo=np.bincount(f,minlength=5).tolist(),
 # riesgo real claramente superior al 5 %: binomial 150 al 5 %, más de 12 fallos ~ p<0,05
 exceso_sec=int((g('mal_sec')*150>12.5).sum()),exceso_fijo=int((g('mal_fijo')*150>12.5).sum()),
 exacto_amplio=g('exacto_amplio').mean(0).tolist(),exacto_visto=g('exacto_visto').mean(0).tolist())
print(json.dumps(res,indent=1)); json.dump(dict(principal=R[0],resumen=res,todos=R),open('panel.json','w'))
