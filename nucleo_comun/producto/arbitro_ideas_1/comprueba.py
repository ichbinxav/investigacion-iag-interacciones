import numpy as np, json, time, itertools, warnings
from math import comb, log2
from scipy.stats import norm, beta
from scipy.optimize import brentq
warnings.filterwarnings('ignore')
t0=time.time(); R={}
def g(k,v): R[k]=v; json.dump(R,open('comprueba.json','w'),indent=1,default=float,ensure_ascii=False); print(k,v,round(time.time()-t0,1),flush=True)
# 1. regla recta a=10.789, H=500, media normal, riesgo 5 %
rng=np.random.default_rng(101); u=(np.arange(4000)+.5)/4000; M=norm.ppf(.5+u/2)
fija=lambda M,d:brentq(lambda N:norm.sf(np.sqrt(N)*M).mean()-d,1e-6,1e9)
esc=np.sqrt(fija(M,.05)/150); a=10.789473684210527
m=norm.ppf(.5+rng.random(8000)/2)*esc; S=np.cumsum(rng.standard_normal((8000,500),dtype=np.float32)+m[:,None].astype(np.float32),1)
W=np.abs(S)>=a; W[:,-1]=True; T=W.argmax(1)+1; E=S[np.arange(8000),T-1]<0
g('1_lentos',dict(media=T.mean(),error=E.mean(),p99=np.quantile(T,.99),maximo=int(T.max()),media_del_1pc_mas_lento=np.sort(T)[-80:].mean(),frac_llega_500=(T==500).mean())); del S,W
# 1b funciones constantes descartadas en las 240 pruebas (misma semilla)
r=np.random.default_rng(7); c=0
for n,k in((3,150),(4,60),(3,30)):
    for t in range(k):
        f=r.integers(0,2,2**n)
        if f.min()==f.max(): c+=1; continue
        if t%2==0: r.dirichlet(np.ones(2**n))
g('1b_constantes_descartadas',c)
# 2
from sklearn.datasets import load_digits, load_breast_cancer
D=load_digits(); r=np.random.default_rng(5); e1=[];e2=[]
def err(cl,y):
    d={}
    for q,v in zip(cl,y): d.setdefault(q,[]).append(v)
    return 1-sum(max(np.bincount(v)) for v in d.values())/len(y)
for _ in range(10):
    i=r.permutation(len(D.target))[:100]; B=D.images[i].reshape(100,4,2,4,2).transpose(0,1,3,2,4).reshape(100,16,4); y=D.target[i]
    k=[[B[j,b].tobytes() for j in range(100)] for b in range(16)]
    e1.append(min(err(k[b],y) for b in range(16))); e2.append(min(err([p+q for p,q in zip(k[b],k[c])],y) for b,c in itertools.combinations(range(16),2)))
g('2_bloques',dict(error_mejor_bloque_unico=[min(e1),np.mean(e1),max(e1)],error_mejor_pareja=[min(e2),np.mean(e2),max(e2)]))
# 3
cu={}
for gd in(2,4,6):
    V=[s for s in itertools.product((-1,1),repeat=8) if abs(sum(s))>=gd]; cu[gd]=sum(sum(s)>=0 for s in V[:40])
g('3_casos_realmente_enumerados',cu)
mal=n=0
for gd in(2,4,6):
    V=np.array([s for s in itertools.product((-1,1),repeat=8) if abs(sum(s))>=gd]); neg=V[V.sum(1)<0]
    for s in V[V.sum(1)>0]:
        b=next(t for t in range(9) if any(not (neg[:,list(T)]==s[list(T)]).all(1).any() for T in itertools.combinations(range(8),t))); n+=1; mal+=b!=(8-gd)//2+1
g('3b_enumeracion_completa',dict(casos=n,fallos=mal))
# 4
q=[]
for ga in(.05,.1,.2,.262,.33,.4,.5):
    for N in(10**3,10**6,10**9,10**12):
        k=int(((1/ga-1)/2)**2+1e-9); Mx=int(1/ga**2+1e-9); lo=max(log2(comb(N,k)),min(N,Mx)); hi=log2(sum(comb(N,i) for i in range(Mx+1))); q.append((ga,N,k,Mx,round(lo,1),round(hi,1),round(hi/lo,1)))
g('4_factor',q)
# 5-7
def conf(X,y):
    d=X.shape[1]; w=[sum(1<<int(j) for j in np.flatnonzero(x)) for x in X]
    return {w[i]^w[j] for i in range(len(y)) for j in range(i) if y[i]!=y[j]}
def minim(C):
    o=[]
    for c in sorted(C,key=lambda v:bin(v).count('1')):
        if not any(a&c==a for a in o): o.append(c)
    return o
def vor(C,d):
    C=list(C);S=[]
    while C:
        j=max(range(d),key=lambda j:sum(c>>j&1 for c in C)); S.append(j); C=[c for c in C if not c>>j&1]
    return S
class Lento(Exception): pass
def existe(C,k,lim,nod):
    # ramifica sobre el conflicto más corto, excluyendo ya probados; poda con conflictos disjuntos
    nod[0]+=1
    if time.time()>lim: raise Lento
    if not C: return []
    if k==0 or min(C)==0: return None
    C=sorted(C,key=lambda v:bin(v).count('1')); u=0;n=0
    for c in C:
        if not c&u: u|=c;n+=1
    if n>k: return None
    mx=max(sum(c>>j&1 for c in C) for j in range(64) if any(c>>j&1 for c in C[:1]) or True) if len(C)<400 else len(C)
    if mx*k<len(C): return None
    c0=C[0]; prob=0
    for j in sorted([j for j in range(64) if c0>>j&1],key=lambda j:-sum(c>>j&1 for c in C)):
        r=existe(list({c&~prob for c in C if not c>>j&1}),k-1,lim,nod)
        if r is not None: return [j]+r
        prob|=1<<j
    return None
bc=load_breast_cancer(); idx=np.random.default_rng(0).permutation(569); aj,ex=idx[:379],idx[379:]
def pr(k,X,y,d,seg):
    C=minim(conf(X,y)); v=vor(C,d); no=[0]
    try: s=existe(C,len(v)-1,time.time()+seg,no); fin=True
    except Lento: s=None;fin=False
    g(k,dict(conflictos_minimales=len(C),voraz=len(v),mejor_que_voraz=s,terminado=fin,nodos=no[0]))
Xt=(bc.data>np.median(bc.data,0)).astype(int); pr('5_cancer_minimo',Xt[aj],bc.target[aj],30,6)
Xa=(bc.data>np.median(bc.data[aj],0)).astype(int); g('7_mediana_solo_ajuste_celdas_cambiadas',int((Xa!=Xt).sum())); pr('7_cancer_mediana_ajuste',Xa[aj],bc.target[aj],30,4)
z=np.random.default_rng(9)
g('7_etiquetas_barajadas_voraz',[len(vor(minim({c for c in conf(Xt[aj],z.permutation(bc.target[aj])) if c}),30)) for _ in range(3)])
Xd=(D.data>=8).astype(int); sel=np.isin(D.target,[0,1,2,3]); Xd=Xd[sel];yd=D.target[sel]; ia=np.random.default_rng(0).permutation(len(yd))[:len(yd)*2//3]
S=[4,10,19,20,27,35,36,44,61]; C=conf(Xd[ia],yd[ia]); ms=sum(1<<j for j in S); tab={}
for i in ia: tab.setdefault(tuple(Xd[i,S]),set()).add(yd[i])
g('6_digitos_S9',dict(diferencias_sin_separar=sum(1 for c in C if not c&ms),patrones_con_mezcla=sum(len(v)>1 for v in tab.values())))
# 8
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
X,y=load_digits(return_X_y=True); p=np.random.default_rng(1).permutation(len(X)); X=X[p];y=y[p]; Xe=X[897:]
cl=OneVsRestClassifier(LogisticRegression(penalty='l1',solver='liblinear',C=.02)).fit(X[:897],y[:897]); W=np.vstack([q.coef_ for q in cl.estimators_]); b=np.array([q.intercept_[0] for q in cl.estimators_])
ref=(Xe@W.T+b).argmax(1); o=np.argsort(-np.abs(W).max(0),kind='stable'); par=[];res=[]
for x in Xe:
    s=b.copy()
    for k in range(65):
        h=s.argmax(); re=o[k:]; low=s[h]-s+16*np.minimum(W[h][None,re]-W[:,re],0).sum(1); low[h]=1
        if (low>0).all() or k==64: break
        s=s+x[o[k]]*W[:,o[k]]
    par.append(k);res.append(h)
g('8_parada',dict(ahorro=1-np.mean(par)/64,cambia_en_el_momento_de_parar=int((np.array(res)!=ref).sum())))
# 9 certificado mínimo con bits en cualquier orden (examen de cáncer, igual partición y modelo que precision)
Xc,yc=load_breast_cancer(return_X_y=True); P=np.random.default_rng(0).permutation(569); k=189; A,Cx=P[:k],P[2*k:]
lo,hi=Xc[A].min(0),Xc[A].max(0); Z=np.clip(np.rint((Xc-lo)/(hi-lo)*4095),0,4095).astype(np.int64)
mo=LogisticRegression(max_iter=2000).fit(Z[A]/4095,yc[A]); sc=4096/abs(mo.coef_).max(); a=np.rint(mo.coef_[0]*sc).astype(np.int64); th=int(np.ceil(-mo.intercept_[0]*sc*4095))
libre=[]
for x in Z[Cx]:
    s=int(a@x); si=s>=th; f=[]; Lm=int(a[a<0].sum())*4095; Um=int(a[a>0].sum())*4095
    for i in range(30):
        for j in range(12):
            bit=x[i]>>j&1
            if (bit==1)==((a[i]>0)==si): f.append(abs(int(a[i]))<<j)
    f.sort(reverse=True); fal=(th-Lm) if si else (Um-th+1); n=0
    while fal>0: fal-=f[n]; n+=1
    libre.append(n)
g('9_certificado_cualquier_orden',dict(casos=len(Cx),media=np.mean(libre),publicado_orden_fijo=42.455))
g('9b_cota95_cascada',dict(cancer_3_de_191=beta.ppf(.95,4,188),sint_3_de_300=beta.ppf(.95,4,297),digitos_1_de_599=beta.ppf(.95,2,598)))
