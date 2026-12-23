from ejecutar import *
from niveles import buscar,minimo
lib=ct.CDLL(str(base/'prioridad.so'))
lib.elegir.argtypes=[ct.c_int]+[P]*9
def nuevo(x):
    j=lib.elegir(n,ptr(u),ptr(x),*args)
    return j,tuple(map(int,st))
def audita(X):
    summary=dict(n=len(X),minimo=0,pasos=0,segunda=0,exactas=0,excesos=[0,0,0],errores=0)
    Y=q.astype('d')
    for start in range(0,len(X),32):
        a=X[start:start+32].astype('d')
        sx=np.max(abs(a),axis=1)/32000
        Z=np.rint(a/sx[:,None])
        high=np.floor((Z+128)/256)*256
        def interval(r):
            mid=(r@Y.T)*sx[:,None]*meta[:,0]+(a@u)[:,None]*meta[:,3]
            gap=np.linalg.norm(a,axis=1)[:,None]*meta[:,1]+np.linalg.norm(a-r*sx[:,None],axis=1)[:,None]*meta[:,2]+1e-4
            return mid-gap,mid+gap
        l,h=interval(high);l2,h2=interval(Z)
        for t,x in enumerate(a):
            idx=np.flatnonzero(h[t]>=l[t].max())
            v=W[idx].astype('d')@x
            L=np.column_stack([l[t,idx],np.maximum(l[t,idx],l2[t,idx]),v])
            H=np.column_stack([h[t,idx],np.minimum(h[t,idx],h2[t,idx]),v])
            assert (L[:,1]<=v).all() and (H[:,1]>=v).all()
            j,stages=buscar(L,H);g,c=minimo(L,H)
            xf=x.astype('f')
            pred,(p,r)=nuevo(xf)
            assert pred==idx[j]==idx[g]==directa(xf)
            assert sum(stages)==p+r and c<=p+r<=c+2
            summary['minimo']+=c;summary['pasos']+=p+r;summary['segunda']+=p;summary['exactas']+=r
            summary['excesos'][p+r-c]+=1
    return summary
info=audita(np.vstack([np.load('devStates.npy'),np.load('70teacher.npy')]))
print(info,flush=True)
(base/'niveles.json').write_text(json.dumps(info,indent=2)+'\n')
