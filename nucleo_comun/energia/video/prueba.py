import numpy as np, json, time, sys, warnings
warnings.filterwarnings('ignore')
from scipy.stats import beta
from sklearn.datasets import load_digits, load_sample_images
from sklearn.neural_network import MLPClassifier
t0=time.time(); N=96; T=60
dig=load_digits(); D=np.kron(dig.images/16.,np.ones((1,4,4))).astype(np.float32); Y=dig.target
rng0=np.random.default_rng(0); perm=rng0.permutation(len(Y)); DTR,DCAL,DEX=perm[:900],perm[900:1350],perm[1350:]
F=[i.mean(2).astype(np.float32)/255 for i in load_sample_images().images]
def clip(r,ids,vida,ruido=.02,contraste=.8):
    f=F[r.integers(2)]; y,x=r.integers(f.shape[0]-N),r.integers(f.shape[1]-N)
    fondo=.35*f[y:y+N,x:x+N]; V=np.repeat(fondo[None],T,0); t=0; on=r.random()<.5
    while t<T:
        d=1+int(r.exponential(vida)); e=min(T,t+d)
        if on:
            g=D[r.choice(ids)]; p=r.uniform(24,40,2); v=r.normal(0,.6,2)*(r.random()<.5)
            for s in range(t,e):
                a,b=np.clip(p+v*(s-t),24,40).astype(int); q=V[s,a:a+32,b:b+32]; q+=contraste*g*(1-q)
        t=e; on=not on
    luz=1+.04*np.sin(2*np.pi*(np.arange(T)/200+r.random()))
    return V*luz[:,None,None].astype(np.float32)+r.normal(0,ruido,V.shape).astype(np.float32)
def red_in(V): return V[:,24:72,24:72].reshape(-1,12,4,12,4).mean((2,4)).reshape(len(V),-1)
# --- red de referencia (solo clips de entrenamiento)
import os, pickle
if os.path.exists('red.pkl'): net,acc=pickle.load(open('red.pkl','rb'))
else:
    r=np.random.default_rng(1); X=[];yy=[]
    for _ in range(12000):
        f=F[r.integers(2)]; y,x=r.integers(f.shape[0]-N),r.integers(f.shape[1]-N); im=.35*f[y:y+N,x:x+N]
        k=10
        if r.random()<.7:
            i=r.choice(DTR); a,b=r.integers(24,41,2); q=im[a:a+32,b:b+32]; im[a:a+32,b:b+32]=q+.8*D[i]*(1-q); k=Y[i]
        X.append(red_in((im*r.uniform(.96,1.04)+r.normal(0,.02,im.shape))[None])[0]); yy.append(k)
    X=np.array(X,np.float32); yy=np.array(yy)
    net=MLPClassifier((96,),max_iter=30,random_state=0,batch_size=128).fit(X[:11000],yy[:11000]); acc=net.score(X[11000:],yy[11000:])
    pickle.dump((net,acc),open('red.pkl','wb'))
print('acierto red',acc,time.time()-t0,flush=True)
B=12 # bloques de 8x8 px
def firma(V,paso): # media por bloque leyendo 1 de cada paso^2 pixeles
    W=V[:,::paso,::paso]; m=8//paso; return W.reshape(T,B,m,B,m).mean((2,4)).reshape(T,-1)
def politica(M,lab):
    m=len(UM);ult=np.zeros(m,int);n=np.ones(m);mal=np.zeros(m)
    for t in range(1,T):
        s=M[t,ult]>UM; n+=s; mal+=(~s)&(lab[ult]!=lab[t]); ult[s]=t
    return np.stack([n/T,mal/T],1)
UM=np.geomspace(.004,.6,36); KS=[1,2,3,4,5,6,8,10,12,15,20,30,60]
fams=['uniforme','global','bloque1','bloque4','bloque16']; LEE=dict(uniforme=0,global_=1)
def evalua(sem,n,ids,vida,**k):
    r=np.random.default_rng(sem); R={f:np.zeros((len(KS) if f=='uniforme' else len(UM),n,2)) for f in fams}; camb=[]
    for c in range(n):
        V=clip(r,ids,vida,**k); lab=net.predict(red_in(V)); camb.append((lab[1:]!=lab[:-1]).mean())
        for j,q in enumerate(KS):
            h=(np.arange(T)//q)*q; R['uniforme'][j,c]=(len(set(h))/T,(lab!=lab[h]).mean())
        P=V.reshape(T,-1); G=np.zeros((T,T),np.float32)
        for i in range(T-1): G[i+1:,i]=np.abs(P[i+1:]-P[i]).mean(1)
        for f,M in [('global',G)]+[('bloque%d'%(p*p),None) for p in (1,2,4)]:
            if M is None:
                S=firma(V,int(int(f[6:])**.5)); M=np.abs(S[:,None]-S[None]).max(2)
            R[f][:,c]=politica(M,lab)
    return R,float(np.mean(camb))
def ucb(k,n): return 1. if k>=n else float(beta.ppf(.95,k+1,n-k))
def elige(R):
    out={}
    for f in fams:
        b=None; n=R[f].shape[1]
        for j in range(len(R[f])):
            if ucb(int((R[f][j,:,1]>.05).sum()),n)<=.05: b=j
            else: break
        out[f]=b
    return out
import os
assert np.isfinite(net.coefs_[0]).all()
nom=sys.argv[1]; NC=int(sys.argv[2]); vida=dict(baja=60,media=20,alta=6)[nom]
C,_=evalua(10,NC,DCAL,vida); el=elige(C); print('calibrado',time.time()-t0,flush=True)
def resume(E,cam):
    o={}
    for f in fams:
        j=el[f]
        if j is None: o[f]=dict(ajuste=None,analiza=1.); continue
        e=E[f][j]; o[f]=dict(ajuste=float((KS if f=='uniforme' else UM)[j]),analiza=round(float(e[:,0].mean()),4),ee=round(float(e[:,0].std()/NC**.5),4),fot_mal=round(float(e[:,1].mean()),4),clips_mal=round(float((e[:,1]>.05).mean()),4))
    return dict(cambios_respuesta=cam,examen=o)
res=dict(acierto_red=acc,clips=NC); res[nom]=resume(*evalua(20,NC,DEX,vida))
def guarda(): json.dump(res,open(f'resultado_{nom}_{NC}.json','w'),indent=1)
guarda()
if nom=='media': res['cambiado']=resume(*evalua(30,NC,DEX,20,ruido=.05,contraste=.35)); guarda()
print(json.dumps(res,indent=0),time.time()-t0)
