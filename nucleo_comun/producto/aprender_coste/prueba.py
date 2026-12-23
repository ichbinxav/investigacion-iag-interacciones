import numpy as np, json, time
from math import comb
from scipy.stats import binom, hypergeom
from scipy.optimize import linprog, brentq
t0=time.time(); R={}; rng=np.random.default_rng(1)
def guarda(): json.dump(R,open('resultado.json','w'),indent=1,default=float)
d=.05
def f_de(m,C): return brentq(lambda f: binom.cdf(C-1,m+C,f)-d,1e-9,1-1e-9)
R['f']={f'm{m}_C{C}':f_de(m,C) for m in (0,1,3,4,10,14,58,100,298,1000) for C in (1,2,3,5)}
# A1: PL exhaustivo sobre TODOS los subconjuntos auditados (sin simetria) frente a formula
A=[]
for H in (4,6,8):
  for m in (0,1,2):
    from itertools import combinations
    S=[[(z>>i)&1 for i in range(H)] for z in range(2**H)]
    c=[sum(x) for x in S]
    M=[[1. if not any(x[i] for i in F) else 0. for x in S] for F in combinations(range(H),m+1)]
    r=linprog(c,A_ub=M,b_ub=[d]*len(M),A_eq=[[1]*len(S)],b_eq=[1])
    g=[comb(H-j,m+1)/comb(H,m+1) for j in range(H+1)]
    j=next(j for j in range(H+1) if g[j]<=d); v=j-1+(g[j-1]-d)/(g[j-1]-g[j])
    A.append(dict(H=H,m=m,PL=r.fun,formula=v))
R['A1']=A; guarda()
# A2: simulacion
def patrones(H):
  yield 'desde_inicio',np.ones(H,bool)
  x=np.zeros(H,bool); x[H//2:]=1; yield 'cambio_mitad',x
  x=np.zeros(H,bool); x[::37]=1; yield 'cada_37',x
  yield 'azar_1%',rng.random(H)<.01
A=[]
H=20000
for m,C in ((10,1),(100,1),(100,3)):
  f=f_de(m,C)
  for n,x in patrones(H):
    F=int(x.sum()); mal=0; N=2000
    aud=rng.random((N,min(F,m+C)))<f
    ex=(np.cumsum(aud,1)<C)&~aud if False else None
    # sin ver antes de la C-esima deteccion, entre los primeros m+C fallos
    cs=np.cumsum(aud,1); sinver=((cs<C)&~aud).sum(1)
    A.append(dict(patron=n,m=m,C=C,f=f,fallos=F,p_exceso=float((sinver>m).mean())))
R['A2']=A; guarda()
# B: perdida frente al que lo sabe todo. k-1 politicas malas que empiezan a fallar en tiempos dados
B=[]; s,a=.5,.1
for H in (1000,10000,100000):
  for D in (5,50):
    for k in (2,5):
      fs=min(1,np.sqrt(D*(k-1)/(H*(s+a))))
      for nom,t in (('fallan_ya',np.zeros(k-1,int)),('escalonado',(np.arange(k-1)*H//(k-1)))):
        for reg,f in (('optima',fs),('1%',.01),('5%',.05)):
          L=[]
          for _ in range(400):
            now=0; sv=0
            for i in range(k-1):
              ini=max(now,t[i]); w=rng.geometric(f)-1 if ini<H else 0
              sv+=min(w,max(0,H-ini)); now=min(H,ini+w+1)
            L.append(f*H*(s+a)+D*sv)
          B.append(dict(H=H,D=D,k=k,patron=nom,regla=reg,f=f,perdida=np.mean(L),cota=2*np.sqrt(H*(s+a)*D*(k-1)),sin_politica=s*H))
R['B']=B; guarda()
# C: digits
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
X,y=load_digits(return_X_y=True); X=X/16; p=rng.permutation(len(X)); q=int(.6*len(X))
aj,ex=p[:q],p[q:]; a1,a2=aj[:q//2],aj[q//2:]
ref=LogisticRegression(max_iter=200).fit(X[a1],y[a1]); 
imp=np.argsort(-np.abs(ref.coef_).sum(0)*X[a1].std(0))[:20]
ch=LogisticRegression(max_iter=200,C=10).fit(X[a1][:,imp],y[a1])
U=[.0,.5,.7,.8,.9,.95,.98,.99,.995]
def tab(I):
  P=ch.predict_proba(X[I][:,imp]); mal=ch.classes_[P.argmax(1)]!=ref.predict(X[I]); c=P.max(1)
  par=np.array([c>=u for u in U]); return par&mal, np.where(par,20,64)   # fallo, lecturas
def corre(Fa,Co,m,C,ini,g):
  H=Fa.shape[1]; f=f_de(m,C); o=g.permutation(H); k=ini; det=0; sv=0; cost=0
  aud=g.random(H)<f
  for t,i in enumerate(o):
    if k>=len(U): cost+=64; continue
    if aud[t]:
      cost+=64
      if Fa[k,i]:
        det+=1; k+=1
        while k<len(U) and False: k+=1
        if det>=C: k=len(U)
    else: cost+=Co[k,i]; sv+=Fa[k,i]
  return 1-cost/(64*H),sv
def rival(Fa,Co,m,g):
  H=Fa.shape[1]; K=len(U)
  n=next(n for n in range(H) if hypergeom.pmf(0,H,m+1,n)<=d/K)
  o=g.permutation(H); A,Z=o[:n],o[n:]; ok=np.where(~Fa[:,A].any(1))[0]
  if len(ok)==0: return 0.,0
  k=ok[0]; return (64*len(Z)-Co[k,Z].sum())/(64*H),Fa[k,Z].sum()
m=14
Fa,Co=tab(a2); g=np.random.default_rng(2)
Haj=len(a2); maj=round(m*Haj/719)
best=max(((np.mean([corre(Fa,Co,maj,C,i,g)[0] for _ in range(40)]),C,i) for C in (1,2,3,4) for i in range(len(U))))
Fe,Ce=tab(ex); g=np.random.default_rng(3)
W=np.array([corre(Fe,Ce,m,best[1],best[2],g) for _ in range(300)]); V=np.array([rival(Fe,Ce,m,g) for _ in range(300)])
q1=lambda Z:dict(ahorro=Z[:,0].mean(),p5=np.quantile(Z[:,0],.05),sinver=Z[:,1].mean(),p_exceso=(Z[:,1]>m).mean())
R['C']=dict(H=len(ex),m=m,elegido_ajuste=dict(C=best[1],umbral=U[best[2]],f=f_de(m,best[1])),nuestro=q1(W),rival=q1(V),
 fijas=[dict(u=U[i],fallos=int(Fe[i].sum()),ahorro=1-Ce[i].mean()/64) for i in range(len(U))])
R['segundos']=time.time()-t0; guarda(); print(json.dumps(R,default=float))
