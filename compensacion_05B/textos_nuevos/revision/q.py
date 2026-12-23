"""Implementacion propia: GPTQ secuencial con H=U D U^T; rotacion Hadamard opcional; cuadriculas varias."""
import numpy as np,scipy.linalg as sl
def had128():
    H=np.array([[1.]]);
    while len(H)<128:H=np.block([[H,H],[H,-H]])
    s=np.random.default_rng(99).choice([-1.,1.],128);return H*s[None,:]/np.sqrt(128)
R=had128() # z = R w (columna) ; ortonormal
def rotW(W):m,n=W.shape;return (W.reshape(m,n//128,128)@R.T.astype('f')).reshape(m,n)
def desW(Z):m,n=Z.shape;return (Z.reshape(m,n//128,128)@R.astype('f')).reshape(m,n)
def rotHess(H):
    n=len(H);H=np.array(H,'f8')
    for a in range(0,n,128):H[a:a+128]=R@H[a:a+128]
    for a in range(0,n,128):H[:,a:a+128]=H[:,a:a+128]@R.T
    return H
def factor(H,am=.01):
    H=np.array(H,'f8');n=len(H);H[np.arange(n),np.arange(n)]+=am*np.trace(H)/n
    K=sl.cholesky(H[::-1,::-1],lower=True,check_finite=False)[::-1,::-1];d=np.diag(K).copy();return np.asfortranarray((K/d[None,:]).astype('f')),d*d
def gaussiana(b,n=400000):
    x=np.sort(np.random.default_rng(5).normal(0,1,n));c=np.quantile(x,(np.arange(2**b)+.5)/2**b)
    for _ in range(400):
        i=np.searchsorted((c[1:]+c[:-1])/2,x);s=np.bincount(i,x,2**b);k=np.bincount(i,minlength=2**b);c=s/k
    c=(c-c[::-1])/2;return c.astype('f')
def gptq(W,H,b,g=128,asim=False,orden=False,tabla=None,rot=False,am=.01,peso='corte'):
    W=np.asarray(W,'f')
    if rot:W=rotW(W);H=rotHess(H)
    m,n=W.shape;G=n//g;N=2**b-1;d=np.diag(H).astype('f8');h=d/d.mean()
    if peso=='corte':h=np.minimum(h,10*np.median(h))
    elif peso=='plano':h=np.ones(n)
    h=h.astype('f').reshape(1,G,g);X=W.reshape(m,G,g);best=np.full((m,G),np.inf,'f');S=np.ones((m,G),'f');Zr=np.zeros((m,G),'f')
    def prueba(s,z):
        s=s.astype('f2').astype('f');s=np.where(s>0,s,1e-7).astype('f')
        if tabla is None:q=np.clip(np.rint(X/s[...,None])+z[...,None],0,N);y=(q-z[...,None])*s[...,None]
        else:y=tabla[np.searchsorted((tabla[1:]+tabla[:-1])/2,X/s[...,None])]*s[...,None]
        e=(h*(X-y)**2).sum(2);u=e<best;best[u]=e[u];S[u]=s[u];Zr[u]=z[u] if np.ndim(z) else z
    if tabla is not None:
        r=np.sqrt((X**2).mean(2))
        for f in np.linspace(.8,1.2,21):prueba(r*f,np.zeros((m,G),'f'))
    elif asim:
        mx=np.maximum(X.max(2),0);mn=np.minimum(X.min(2),0)
        for a in np.linspace(1,.6,9):
            for c in np.linspace(1,.6,9):s=(mx*a-mn*c)/N;prueba(s,np.clip(np.rint(-mn*c/np.maximum(s,1e-12)),0,N).astype('f'))
    else:
        mx=np.abs(X).max(2)
        for f in np.linspace(1,.4,40):prueba(2*mx*f/N,np.full((m,G),2.**(b-1),'f'))
    p=np.argsort(-d,kind='stable') if orden else np.arange(n)
    if n>1000: # poca memoria: factor en el sitio
        import comp
        if orden:H=np.asarray(H)[np.ix_(p,p)]
        caja=[H if H.dtype==np.float64 else np.array(H,'f8')];del H;U,_=comp.ldl(caja,am,propia=True);U=np.asfortranarray(U,'f')
    else:U,_=factor(H[np.ix_(p,p)],am)
    E=np.zeros((m,n),'f',order='F');Y=np.empty((m,n),'f');mid=None if tabla is None else (tabla[1:]+tabla[:-1])/2
    for k in range(n):
        j=p[k];t=W[:,j].copy()
        if k:t+=E[:,:k]@U[:k,k]
        s=S[:,j//g];z=Zr[:,j//g]
        y=(np.clip(np.rint(t/s)+z,0,N)-z)*s if tabla is None else tabla[np.searchsorted(mid,t/s)]*s
        E[:,k]=W[:,j]-y;Y[:,j]=y
    return desW(Y) if rot else Y
def err(W,Y,H):
    e=np.asarray(W,'f8')-Y;w=np.asarray(W,'f8');H=np.asarray(H,'f8');return float(((e@H)*e).sum()/((w@H)*w).sum())
