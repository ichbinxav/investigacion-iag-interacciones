"""Indice con miradores: encuentra p con g = h(p(x)), h desconocida y con perdida, sin recorrer la biblioteca."""
import sys,time,numpy as np
S=24
def tabla_rasgos(V,T,k):
    M=np.zeros((k,len(V)),np.int64)
    for b,x in enumerate(T):
        for c in range(k): M[c]|=(V[:,x]==c).astype(np.int64)<<b
    return M
def vistas(V,T):
    o=np.zeros(len(V),np.int64)
    for x in T: o|=np.int64(1)<<V[:,x].astype(np.int64)
    return np.bitwise_count(o)
def construye(V,k,B,modo,r):
    N,m=V.shape; mejor=np.full(N,99); cual=np.zeros(N,int); Ts=[]
    for b in range(B):
        if modo=='azar' or b==0: T=r.permutation(m)[:S]
        else:   # lo dicta una pieza mal colocada: puntos de sus clases mas grandes
            q=np.flatnonzero(mejor==mejor.max()); v=V[r.choice(q)]; tam=np.bincount(v,minlength=k)+r.random(k)*.5
            T=np.argsort(-tam[v]+r.random(m)*1e-3)[:S]
        d=vistas(V,T); Ts.append(T); w=d<mejor; mejor[w]=d[w]; cual[w]=b
    K,I=[],[]
    for b in range(B):
        ids=np.flatnonzero(cual==b)
        if not len(ids): continue
        M=tabla_rasgos(V[ids],Ts[b],k); primero=V[ids,Ts[b][0]]; nz=M!=0; nz[primero,np.arange(len(ids))]=False
        for sub in range(1<<k):
            col=np.array([sub>>c&1 for c in range(k)],bool)
            ok=~((col[:,None]&~nz).any(0))
            if ok.any(): K.append((np.int64(b)<<S)|np.bitwise_or.reduce(np.where(col[:,None],M,0),0)[ok]); I.append(ids[ok].astype(np.int32))
    K=np.concatenate(K); I=np.concatenate(I); o=np.argsort(K,kind='stable'); return Ts,K[o],I[o]
def busca(ix,g):
    Ts,K,I=ix; q=np.array([(b<<S)|sum(int(g[x]^g[T[0]])<<i for i,x in enumerate(T)) for b,T in enumerate(Ts)],np.int64)
    a,z=np.searchsorted(K,q,'left'),np.searchsorted(K,q,'right')
    return np.concatenate([I[i:j] for i,j in zip(a,z)]) if len(a) else I[:0]
def compatible(V,g): # verifica en todos los puntos
    u=np.zeros(len(V),np.int64); c=u.copy()
    for x in range(V.shape[1]):
        t=np.int64(1)<<V[:,x].astype(np.int64)
        if g[x]: u|=t
        else: c|=t
    return (u&c)==0
def biblioteca(tipo,N,k,m,r):
    if tipo=='azar': return r.integers(0,k,(N,m)).astype(np.uint8)
    x,y=r.integers(0,64,(2,m)); a=r.integers(0,64,(N,5))   # formulas: cuadraticas con cociente y resto
    z=a[:,:1]*x*x+a[:,1:2]*y*y+a[:,2:3]*x*y+a[:,3:4]*x+a[:,4:5]*y
    V=((z//8)%k).astype(np.uint8); return np.unique(V,axis=0)
if __name__=='__main__':
    tipo,N,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=np.random.default_rng(46); m=48
    V=biblioteca(tipo,N,k,m,r); N=len(V); print(tipo,'N',N,'k',k,'puntos',m)
    W=[]
    for i in range(150):
        p=r.integers(N); h=r.permutation(k)%2; W.append((p,h[V[p]]))
    Z=[r.integers(0,2,m) for _ in range(150)]
    R=30 if N<2e5 else 5; modos=[(a.split(':')[0],int(a.split(':')[1])) for a in sys.argv[4:]]
    t=time.time(); ref=[np.flatnonzero(compatible(V,g)) for _,g in W[:R]]; tb=(time.time()-t)/R
    print('recorrerlas todas: ms',round(1e3*tb,2))
    for modo,B in modos:
        t=time.time(); ix=construye(V,k,B,modo,r); tc=time.time()-t
        t=time.time(); C=[busca(ix,g) for _,g in W]; F=[c[compatible(V[c],g)] for c,(_,g) in zip(C,W)]; tq=(time.time()-t)/150
        D=[busca(ix,g) for g in Z]; hay=sum(compatible(V[c],g).any() for c,g in zip(D,Z) if len(c))
        print(modo,'B',B,'copias/pieza',round(len(ix[1])/N,1),'perdidas',sum(p not in f for f,(p,_) in zip(F,W)),'!=recorrido',sum(set(a)!=set(b) for a,b in zip(ref,F)),
          'candidatas media/max',round(np.mean([len(c) for c in C]),1),max(map(len,C)),'finales',round(np.mean([len(f) for f in F]),2),
          'mundo ajeno: cand',round(np.mean([len(c) for c in D]),2),'pred',round(len(ix[1])/2**(S-1),2),'falsas',hay,'ms',round(1e3*tq,2),'construir s',round(tc,1),flush=True)
