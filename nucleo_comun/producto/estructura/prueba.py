import json, math, numpy as np
from itertools import product
R={}; g=np.random.default_rng(0)
def guarda(k,v): R[k]=v; print(k,v,flush=True); json.dump(R,open('resultados.json','w'),indent=1,ensure_ascii=False)
def cola(k,n,p):  # P(Bin(n,p)<=k)
    if k<0: return 0.
    if p<=0: return 1.
    if p>=1: return float(k>=n)
    L=[math.lgamma(n+1)-math.lgamma(j+1)-math.lgamma(n-j+1)+j*math.log(p)+(n-j)*math.log1p(-p) for j in range(k+1)]
    a=max(L); return min(1.,math.exp(a)*sum(math.exp(l-a) for l in L))
def sup(k,n,d):
    if k>=n: return 1.
    lo,hi=k/n,1.
    for _ in range(45):
        p=(lo+hi)/2; lo,hi=(p,hi) if cola(k,n,p)>d else (lo,p)
    return hi
def inf(k,n,d): return 1-sup(n-k,n,d)
# 1. todas las funciones de 4 bits: coste medio optimo (uniforme) frente a influencia total
n=4; F=np.arange(65536); bit=[(F>>x)&1 for x in range(16)]; V={}; memo={}
def val(c):   # c: tupla en {0,1,2}; coste medio optimo restante
    if c in memo: return memo[c]
    pts=[sum(b<<i for i,b in enumerate(z)) for z in product(*[(0,1) if t==2 else (t,) for t in c])]
    s=sum(bit[p] for p in pts); cte=(s==0)|(s==len(pts)); best=np.full(65536,99.)
    for i in range(n):
        if c[i]==2: best=np.minimum(best,1+.5*(val(c[:i]+(0,)+c[i+1:])+val(c[:i]+(1,)+c[i+1:])))
    memo[c]=np.where(cte,0,best); return memo[c]
D=val((2,)*n); I=sum((bit[x]!=bit[x^(1<<i)]).astype(float) for x in range(16) for i in range(n))/16
guarda('1_teorema_4bits',dict(violaciones=int((D<I-1e-9).sum()),iguales=int((np.abs(D-I)<1e-9).sum()),hueco_medio=float((D-I).mean()),hueco_max=float((D-I).max())))
# 2. falsos descartes en el borde y potencia
d=.025
for m in (50,150,300):
    kmin=next(k for k in range(m+1) if inf(k,m,d)>.5)
    out={f'p={p}':float((g.binomial(m,p,20000)>=kmin).mean()) for p in (.5,.6,.7,.8,1.)}
    guarda(f'2_descarta_m{m}',dict(kmin=kmin,**out))
# 3. falsos sigue: K=16 reglas independientes con riesgo = limite
for a in (.01,.05):
    K=16; m=700 if a==.01 else 300; kmax=max([k for k in range(60) if sup(k,m,d/K)<=a],default=-1)
    x=g.binomial(m,a,(20000,K)); guarda(f'3_sigue_a{a}',dict(m=m,fallos_max=kmax,falso=float((x<=kmax).any(1).mean())))
# 4. paridad completa
guarda('4_paridad',dict(casos=next(m for m in range(1,50) if inf(m,m,d)>.5)))
# 5. digitos: modelo lineal, coste 1 por pixel
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
X,y=load_digits(return_X_y=True); o=g.permutation(len(X)); X,y=X[o],y[o]
M=LogisticRegression(C=.01,max_iter=300).fit(X[:600],y[:600]); W,b=M.coef_,M.intercept_
def analiza(X):
    S=X@W.T+b; r=S.argmax(1); N=len(X); sens=np.zeros((N,64),bool); clb=np.zeros(N)
    for c in range(10):
        dW=W[r]-W[c]; mar=(S[np.arange(N),r]-S[:,c]); otros=r!=c
        baja=dW*X-np.minimum(0,16*dW)              # cuanto puede bajar el margen cambiando ese pixel
        sens|=(baja>mar[:,None])&otros[:,None]
        B=np.sort(baja,1); lib=(np.cumsum(B,1)<=mar[:,None]).sum(1)   # maximo de pixeles sin leer para este rival
        clb=np.maximum(clb,np.where(otros,64-lib,0))
    return r,sens,clb
mu=X[:600].mean(0); imp=(W.std(0)*X[:600].std(0)); orden=np.argsort(-imp)
def pref(X):  # puntuaciones tras leer k pixeles, resto a la media
    Z=(X-mu)[:,orden]; T=np.zeros((len(X),65,10)); T[:,1:]=np.cumsum(Z[:,:,None]*W.T[orden][None],1); return T+(mu@W.T+b)
def margen(T): s=np.sort(T,2); return s[...,-1]-s[...,-2]
r2,_,_=analiza(X[600:1200]); T2=pref(X[600:1200]); G2=margen(T2); A2=T2.argmax(2)
reglas=[('fija',k) for k in (8,16,24,32,40,48)]
def aplica(q,T,G,A,r):
    N=len(r)
    if q[0]=='fija': k=np.full(N,q[1])
    else: h=G>=q[1]; h[:,:4]=False; h[:,64]=True; k=h.argmax(1)
    return k,A[np.arange(N),k]!=r
reglas+=[('margen',float(t)) for t in np.quantile(G2[:,64],np.linspace(.05,.8,10))]
E=X[1200:]; r,sens,clb=analiza(E); T=pref(E); G=margen(T); A=T.argmax(2); m=300
p1=sens[np.arange(m),g.integers(0,64,m)]; k=int(p1.sum())
lee=clb/64; h=math.sqrt(math.log(1/d)/(2*m))
# regla exacta: orden fijo y parar cuando ningun valor posible cambia la respuesta
def exacta(X,r):
    q=np.full(len(X),64); 
    for t in range(64,-1,-1):
        L=orden[:t]; NL=orden[t:]; S=X[:,L]@W[:,L].T+b
        peor=np.stack([S[np.arange(len(X)),r]-S[:,c]+np.minimum(0,16*(W[r]-W[c])[:,NL]).sum(1) for c in range(10)],1); peor[np.arange(len(X)),r]=1
        ok=(peor>0).all(1); q=np.where(ok,t,q)
    return q
qx=exacta(E,r)
guarda('5_techo',dict(p_inf=inf(k,m,d),cambio_unico=k/m,techo_cambio=1-inf(k,m,d),techo_exacto_cert=1-lee[:m].mean()+h,resto_p=float(sens[m:].mean()),resto_techo_cert=float(1-lee[m:].mean()),ahorro_regla_exacta=float(1-qx.mean()/64),violaciones=int((qx<clb).sum()),pixeles_constantes=int((X[:600].std(0)==0).sum()),acierto_modelo=float((r==y[1200:]).mean())))
filas=[]
for a in (.01,.05,.10):
  for q in reglas:
    k_,f=aplica(q,T,G,A,r); n1=int(f[:m].sum()); s=1-k_/64; sL=s[:m].mean()-math.sqrt(math.log(2*16/d)/(2*m))
    filas.append(dict(alfa=a,regla=q,fallos=n1,sup=round(sup(n1,m,d/32),4),ahorro=round(float(s[:m].mean()),3),ahorro_inf=round(float(sL),3),pasa=bool(sup(n1,m,d/32)<=a and sL>=.5),resto_fallo=round(float(f[m:].mean()),4),resto_ahorro=round(float(s[m:].mean()),3)))
guarda('5_reglas',filas)
# 6. fallos esperados
N=64; f=lambda x:(x.sum(-1)>=N-1); x=np.ones((N,N)); x[np.arange(N),np.arange(N)]=0
guarda('6a',dict(sensibles=int((f(x)!=True).sum()),certificado=N-1))
dd=16; tab=g.integers(0,2,2**dd); m=150; u=g.integers(0,2**dd,m); Y=g.integers(0,2,(m,N)); Y[:,-1]=(Y[:,:-1].sum(1)+tab[u])%2
resp=Y.sum(1)%2; i=g.integers(0,N,m); Y2=Y.copy(); Y2[np.arange(m),i]^=1
guarda('6b',dict(p=float((Y2.sum(1)%2!=resp).mean()),veredicto_cambio='descarta',lecturas_que_bastan=dd,de=N,acierto_con_16=float((tab[u]==resp).mean()),cota_colision=m*(m-1)/2**(dd+1)))
