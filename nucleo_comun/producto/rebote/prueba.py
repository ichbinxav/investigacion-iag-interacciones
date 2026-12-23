import json, numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from scipy.stats import binom
X,Y=load_digits(return_X_y=True); K=[16,24,32,40,48,56,64]; R=.01
T=np.r_[np.inf,np.linspace(30,0,121)]
def aparatos(X,rng):
    I=X.reshape(-1,8,8); m=I.copy(); m[:,:,4]=0; s=np.zeros_like(I); s[:,:,1:]=I[:,:,:-1]
    d={'normal':I,'luz60':I*.6,'ruido':np.clip(I+rng.normal(0,2,I.shape),0,16),'corrida':s,'saturada':np.minimum(I*1.8,16),'columna_muerta':m}
    return {k:v.reshape(-1,64) for k,v in d.items()}
def prepara(X,W,b,mu,orden):
    cl=[];ma=[]
    for k in K:
        Z=np.tile(mu,(len(X),1)); o=orden[:k]; Z[:,o]=X[:,o]; S=Z@W.T+b
        q=np.sort(S,1); cl.append(S.argmax(1)); ma.append(q[:,-1]-q[:,-2])
    cl=np.array(cl); ma=np.array(ma); ma[-1]=np.inf
    return cl,ma
def corre(cl,ma,t):
    para=ma>t if np.isfinite(t) else np.isinf(ma)
    e=para.argmax(0); return cl[e,np.arange(cl.shape[1])]!=cl[-1], np.array(K)[e]
ok=lambda f,n: binom.cdf(f,n,R)<=.05
def elige_t(cl,ma):
    b=np.inf
    for t in T:
        f,_=corre(cl,ma,t)
        if not ok(f.sum(),len(f)): break
        b=t
    return b
def elige_k(cl):
    b=64
    for i in range(len(K)-1,-1,-1):
        f=cl[i]!=cl[-1]
        if not ok(f.sum(),len(f)): break
        b=K[i]
    return b
def res(cl,ma,t):
    f,c=corre(cl,ma,t); return dict(fallos=int(f.sum()),n=len(f),pct=round(100*f.mean(),2),p=float(binom.sf(f.sum()-1,len(f),R)),pix=round(float(c.mean()),1))
sal=[]
for s in range(5):
    rng=np.random.default_rng(s); p=rng.permutation(len(X)); A=aparatos(X,rng); tr,ce,ex=p[:600],p[600:1200],p[1200:]
    M=LogisticRegression(C=.05,max_iter=1000).fit(X[tr],Y[tr]); W,b=M.coef_,M.intercept_; mu=X[tr].mean(0)
    orden=np.argsort(-(W.var(0)*X[tr].var(0)))
    P={a:(prepara(V[ce],W,b,mu,orden),prepara(V[ex],W,b,mu,orden)) for a,V in A.items()}
    t0=elige_t(*P['normal'][0])
    mz=[(P[a][0][0][:,i*100:i*100+100],P[a][0][1][:,i*100:i*100+100]) for i,a in enumerate(P)]
    tm=elige_t(np.concatenate([q[0] for q in mz],1),np.concatenate([q[1] for q in mz],1))
    r={}
    for a,(c,e) in P.items():
        k=elige_k(c[0]); tp=elige_t(*c); i=K.index(k); fk=int((e[0][i]!=e[0][-1]).sum())
        r[a]=dict(acierto_completo=round(float((e[0][-1]==Y[ex]).mean()),3),traslado=res(*e,t0),propio=res(*e,tp),t_propio=float(tp),mezcla=res(*e,tm),rival_pix=k,rival_fallos=fk)
        r[a]['ahorro_propio_pct']=round(100*(1-r[a]['propio']['pix']/k),1)
    sal.append(dict(semilla=s,t0=float(t0),t_mezcla=float(tm),r=r)); json.dump(sal,open('resultados.json','w'),indent=1)
    print('semilla',s,'t0',t0,'t mezcla',tm,'media mezcla %',round(np.mean([v['mezcla']['pct'] for v in r.values()]),2))
    for a,v in r.items(): print(f"  {a:15} acierto {v['acierto_completo']} | traslado {v['traslado']['pct']}% p={v['traslado']['p']:.3g} pix {v['traslado']['pix']} | propio {v['propio']['pct']}% p={v['propio']['p']:.3g} pix {v['propio']['pix']} rival {v['rival_pix']} (fallos {v['rival_fallos']}) ahorro {v['ahorro_propio_pct']}% | mezcla {v['mezcla']['pct']}% p={v['mezcla']['p']:.3g}")
