# genera curvas de aprendizaje; 18 redes a la vez por tarea. Para a los 24 s y guarda lo hecho.
import numpy as np, time
from sklearn.datasets import load_digits, make_classification
t0=time.time(); D=load_digits(); XD=(D.data/16-.3).astype('f4'); yD=D.target
C=18; H=24; NT,NV,NX,B=192,128,400,32; ETAPAS=(1,3,9,27)
def tarea(s,sint):
    r=np.random.default_rng(s+(10**6 if sint else 0)); K=5
    if sint:
        X,y=make_classification(NT+NV+NX,64,n_informative=12,n_redundant=10,n_classes=K,class_sep=1.5,random_state=s); X=(X/X.std()*.4).astype('f4')
    else:
        c=r.choice(10,K,replace=False); i=np.flatnonzero(np.isin(yD,c)); i=r.permutation(i)[:NT+NV+NX]
        X=XD[i]+r.normal(0,.35,(len(i),64)).astype('f4'); y=np.searchsorted(np.sort(c),yD[i])
    y=y.copy(); m=r.random(NT)<.1; y[:NT][m]=r.integers(0,K,m.sum())
    lr=10**r.uniform(-3,.5,C); mom=r.choice([0,.9],C); wd=10**r.uniform(-5,-1.5,C); cos=r.random(C)<.5
    anch=r.choice([4,8,24],C); esc=10**r.uniform(-1,.3,C)
    M=(np.arange(H)[None]<anch[:,None]).astype('f4')[:,None]          # neuronas activas
    W=[(r.normal(size=(C,64,H))/8*esc[:,None,None]).astype('f4'),np.zeros((C,1,H),'f4'),(r.normal(size=(C,H,K))/5*esc[:,None,None]).astype('f4'),np.zeros((C,1,K),'f4')]
    V=[np.zeros_like(w) for w in W]; Y=np.eye(K,dtype='f4')[y]; f=lambda a:a.astype('f4')[:,None,None]
    def pasa(X):
        h=np.maximum(X@W[0]+W[1],0)*M; z=h@W[2]+W[3]; z=z-z.max(-1,keepdims=True); p=np.exp(z); return h,p/p.sum(-1,keepdims=True)
    def nota(a,b):
        p=pasa(X[a:b])[1]; ok=np.isfinite(p).all((1,2)); ac=(p.argmax(-1)==y[a:b]).mean(1)
        l=-np.log(np.take_along_axis(p,y[None,a:b,None].repeat(C,0),2)[...,0]+1e-9).mean(1)
        return np.where(ok,ac,0.),np.where(ok,ac-1e-4*l,-1.)
    val=[]
    for e in range(1,28):
        per=r.permutation(NT); L=f(lr*np.where(cos,.5*(1+np.cos(np.pi*(e-1)/27)),1))
        for j in range(0,NT,B):
            b=per[j:j+B]; h,p=pasa(X[b]); d=(p-Y[b])/B; g2=h.transpose(0,2,1)@d; dh=(d@W[2].transpose(0,2,1))*(h>0)
            for q,g in enumerate((X[b].T@dh,dh.sum(1,keepdims=True),g2,d.sum(1,keepdims=True))):
                if q in(0,2): g=g+f(wd)*W[q]
                V[q]=f(mom)*V[q]+g; W[q]=W[q]-L*V[q]
        if e in ETAPAS: val.append(nota(NT,NT+NV)[1])
    return np.array(val),nota(NT+NV,len(X))[0]
if __name__=='__main__':
    R={0:[],1:[]}
    with np.errstate(all='ignore'):
        for s in range(400):
            for sint in ((0,1) if s%5==0 else (0,)):       # una sintética por cada cinco normales
                R[sint].append(tarea(s,sint))
            if s%20==0 or time.time()-t0>24:
                np.savez('curvas.npz',**{f'{n}{k}':np.array([x[i] for x in R[k]]) for k in R for i,n in enumerate(('val','test'))}); print(s,round(time.time()-t0,1),flush=True)
            if time.time()-t0>24: break
    np.savez('curvas.npz',**{f'{n}{k}':np.array([x[i] for x in R[k]]) for k in R for i,n in enumerate(('val','test'))})
