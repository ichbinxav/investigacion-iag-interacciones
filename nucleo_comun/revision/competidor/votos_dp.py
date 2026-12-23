"""Parada óptima para votos: estados = recuentos por clase; prototipos = imágenes de entrenamiento (o matriz de confusiones)."""
from comun import *
import itertools
CAP=7
def estados(cap=CAP):
    S=[]; 
    for n in range(cap+1):
        for comb in itertools.combinations_with_replacement(range(10),n): S.append(np.bincount(comb,minlength=10) if n else np.zeros(10,int))
    return np.array(S)
S=estados(); ID={tuple(x):i for i,x in enumerate(S.tolist())}; NV=S.sum(1); LID=S.argmax(1)
SIG=np.array([[ID.get(tuple(x+np.eye(10,dtype=int)[k]),-1) for k in range(10)] for x in S])
def modelo(ad,tren,tipo='prototipos',a=5.):
    Cn=np.array([np.bincount(ad.v[i],minlength=10) for i in tren],float); w=Cn.argmax(1)
    M=np.stack([Cn[w==z].sum(0) if (w==z).any() else np.ones(10) for z in range(10)])+1; M/=M.sum(1,keepdims=True)
    if tipo=='confusion': P=M; pi=np.bincount(w,minlength=10)/len(w); W=np.arange(10)
    else: P=(Cn+a*M[w])/(Cn.sum(1,keepdims=True)+a); pi=np.ones(len(w))/len(w); W=w
    lp=np.log(P); pred=np.zeros((len(S),10)); q=np.zeros((len(S),10)); H=np.eye(10)[W]
    for i in range(0,len(S),1000):
        l=S[i:i+1000]@lp.T; l-=l.max(1,keepdims=True); l=np.exp(l)*pi; l/=l.sum(1,keepdims=True); pred[i:i+1000]=l@P; q[i:i+1000]=l@H
    return pred, 1-q[np.arange(len(S)),LID], q
def dp(pred,perr,lam,minimo=0):
    """Valor de parar o seguir por recuento; al llegar al tope de votos se para."""
    V=np.zeros(len(S)); para=np.zeros(len(S),bool)
    for n in range(CAP,-1,-1):
        i=np.flatnonzero(NV==n); st=lam*perr[i]
        if n==CAP: V[i]=st; para[i]=True; continue
        c=1+(pred[i]*V[SIG[i]]).sum(1); para[i]=(st<=c)&(n>=minimo); V[i]=np.where(para[i],st,c)
    return para
def camino(ad,casos):                              # estado y fallo tras n=0..CAP votos
    X=np.zeros((len(casos),CAP+1),int); F=np.zeros((len(casos),CAP+1))
    for r,i in enumerate(casos):
        c=np.zeros(10,int); g=set(ad.gana[i].tolist())
        for n in range(CAP+1):
            if n: c[ad.v[i][n-1]]+=1
            X[r,n]=ID[tuple(c.tolist())]; F[r,n]=int(c.argmax()) not in g
    return X,F
def aplica(para,X,F):
    t=para[X].argmax(1); i=np.arange(len(X)); return t.astype(float),F[i,t]
