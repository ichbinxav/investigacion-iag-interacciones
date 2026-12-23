import numpy as np, vq, time
from vq import f4
# ---------- AQLM: diccionarios aditivos por matriz (o compartidos)
def recon(cod,CB,seg,s):  # cod R x G x M ; CB nseg x M x 256 x 8
    R,G,M=cod.shape; y=np.zeros((R,G,8),'f4')
    for m in range(M): y+=CB[seg[None,:],m,cod[:,:,m]]
    return y.reshape(R,G*8)*s[:,None]
def asigna(X,w,CB,seg,haz=16,barr=1):
    R,C=X.shape;M=CB.shape[1];cod=np.empty((R,C//8,M),'u1');X=f4(X);w=f4(w);CB=f4(CB);seg=np.ascontiguousarray(seg,'i4')
    vq.L.aq_diag(X.ctypes.data,R,C,w.ctypes.data,M,CB.ctypes.data,seg.ctypes.data,haz,barr,cod.ctypes.data);return cod
def ls_dicc(datos,M,nseg,seg,CBant):
    """Minimos cuadrados cerrados por dimension. datos: lista (X normalizado, w por columna, s2 por fila, cod)"""
    CB=CBant.copy();K=256*M
    for sg in range(nseg):
        gs=np.where(seg==sg)[0]
        for d in range(8):
            A=np.zeros((K,K));b=np.zeros(K)
            for X,w,s2,cod in datos:
                R=len(X);pw=(s2[:,None]*w[gs*8+d][None]).ravel();x=X[:,gs*8+d].ravel();c=[cod[:,gs,m].ravel().astype('i8') for m in range(M)]
                for m in range(M):
                    b[m*256:m*256+256]+=np.bincount(c[m],pw*x,256)
                    for q in range(m,M):
                        h=np.bincount(c[m]*256+c[q],pw,65536).reshape(256,256);A[m*256:m*256+256,q*256:q*256+256]+=h
                        if q!=m:A[q*256:q*256+256,m*256:m*256+256]+=h.T
            lam=1e-4*np.trace(A)/K;ant=CBant[sg,:,:,d].ravel().astype('f8');CB[sg,:,:,d]=np.linalg.solve(A+lam*np.eye(K),b+lam*ant).reshape(M,256)
    return CB
def kmedias(P,pes,k,rng,it=12):
    c=P[rng.choice(len(P),k,replace=False,p=pes/pes.sum())].copy()
    for _ in range(it):
        a=((c**2).sum(1)[None]-2*P@c.T).argmin(1);n=np.bincount(a,pes,k)
        for d in range(P.shape[1]): c[:,d]=np.where(n>0,np.bincount(a,pes*P[:,d],k)/np.maximum(n,1e-30),P[rng.integers(len(P),size=k),d])
    return c,a
def aqlm(mats,M,nseg=1,it=25,haz=16,seed=0,filas_max=None,log=None):
    """mats: lista (W, h=diag(H)). Comparten diccionarios. Devuelve CB, [(cod, s)], seg"""
    rng=np.random.default_rng(seed);C=mats[0][0].shape[1];G=C//8;seg=np.arange(G)*nseg//G;D=[]
    for W,h in mats:
        s=np.sqrt((W**2*h).sum(1)/h.sum())+1e-12;w=h/h.mean();idx=np.arange(len(W))
        if filas_max and len(W)>filas_max: idx=np.sort(rng.choice(len(W),filas_max,replace=False))
        D.append([f4(W[idx]/s[idx,None]),f4(w),s[idx]**2/np.mean(s**2)*0+(s[idx]**2)*h.mean()])
    norm=np.mean([d[2].mean() for d in D])
    for d in D:d[2]=d[2]/norm
    CB=np.zeros((nseg,M,256,8),'f4')
    for sg in range(nseg): # residuo k-medias
        gs=np.where(seg==sg)[0];P=np.concatenate([d[0].reshape(-1,G,8)[:,gs].reshape(-1,8) for d in D]);pes=np.concatenate([(d[2][:,None]*d[1].reshape(G,8)[gs].mean(1)[None]).ravel() for d in D])
        if len(P)>150000:i=rng.choice(len(P),150000,replace=False);P,pes=P[i],pes[i]
        P=P.copy()
        for m in range(M):CB[sg,m],a=kmedias(P,pes.astype('f8'),256,rng);P-=CB[sg,m][a]
    hist=[];ant=None
    for k in range(it):
        datos=[];num=den=0
        for X,w,s2 in D:
            cod=asigna(X,w,CB,seg,haz);y=recon(cod,CB,seg,np.ones(len(X),'f4'));num+=(((X-y)**2*w).sum(1)*s2).sum();den+=((X**2*w).sum(1)*s2).sum();datos.append((X,w,s2,cod))
        hist.append(num/den);CB=f4(ls_dicc(datos,M,nseg,seg,CB))
        if k>6 and hist[-2]-hist[-1]<2e-4*hist[-1]:break
    CB=CB.astype('f2').astype('f4');out=[]
    for W,h in mats: # asignacion final de todas las filas, escala FP16 ajustada, y otra vuelta
        s=(np.sqrt((W**2*h).sum(1)/h.sum())+1e-12).astype('f2').astype('f4')
        for _ in range(2):
            cod=asigna(W/s[:,None],h/h.mean(),CB,seg,haz);y=recon(cod,CB,seg,np.ones(len(W),'f4'));s2=((W*y*h).sum(1)/np.maximum((y*y*h).sum(1),1e-30)).astype('f2').astype('f4')
            s=np.where(s2>0,s2,s)
        out.append((cod,s))
    return CB,out,seg,hist
def bytes_aqlm(R,C,M,nseg,capas=1): return R*C//8*M+2*R+nseg*M*256*8*2/capas
def aqlm_H(W,H,CB,cod,s,seg,rondas=6,haz=8,log=print):
    """Ajuste con H completa: codigos por descenso ciclico; diccionarios por gradiente conjugado; escalas cerradas."""
    W=f4(W);H=f4(H);R,C=W.shape;M=CB.shape[1];CB=f4(CB);s=f4(s);seg4=np.ascontiguousarray(seg,'i4');G=C//8;nseg=CB.shape[0]
    base=float(((W@H)*W).sum());per=lambda Y:float((((W-Y)@H)*(W-Y)).sum())/base
    Y=f4(recon(cod,CB,seg,s));h=[per(Y)];mejor=(h[0],CB.copy(),cod.copy(),s.copy())
    idx=(seg[None,:,None]*M*256+np.arange(M)[None,None]*256)
    def AT(Z): # R x C -> dicc
        Z=(Z*s[:,None]).reshape(R,G,8);o=np.zeros((nseg*M*256,8));J=(idx+cod)
        for m in range(M):
            j=J[:,:,m].ravel()
            for d in range(8):o[:,d]+=np.bincount(j,Z[:,:,d].ravel(),nseg*M*256)
        return o
    A=lambda c:recon(cod,f4(c.reshape(nseg,M,256,8)),seg,s)
    for k in range(rondas):
        vq.L.aq_H(W.ctypes.data,Y.ctypes.data,s.ctypes.data,R,C,H.ctypes.data,M,CB.ctypes.data,seg4.ctypes.data,haz,1,1,cod.ctypes.data)
        x=CB.reshape(-1,8).astype('f8');r=AT((W-A(x))@H);cnt=np.bincount((idx+cod).ravel(),minlength=len(x))[:,None];pre=1/np.maximum(cnt,1);z=pre*r;p=z.copy();rz=(r*z).sum()
        for _ in range(15):
            q=AT(A(p)@H);al=rz/max((p*q).sum(),1e-30);x+=al*p;r-=al*q;z=pre*r;n=(r*z).sum();p=z+n/rz*p;rz=n
        CB=f4(x.reshape(nseg,M,256,8).astype('f2'));U=A(CB)/s[:,None];UH=U@H;s=f4((((W*UH).sum(1))/np.maximum((U*UH).sum(1),1e-30)).astype('f2'));Y=f4(recon(cod,CB,seg,s));e=per(Y);h.append(e)
        if e<mejor[0]:mejor=(e,CB.copy(),cod.copy(),s.copy())
        else:break
    return mejor,h
# ---------- Hadamard de orden 896, 128, 4864, 28, 76 (Sylvester x Paley II)
def paley2(q):
    res=set((i*i)%q for i in range(1,q));chi=lambda a:0 if a%q==0 else(1 if a%q in res else -1)
    Q=np.array([[chi(i-j) for j in range(q)] for i in range(q)]);S=np.block([[np.zeros((1,1)),np.ones((1,q))],[np.ones((q,1)),Q]])
    return np.kron(S,np.array([[1,1],[1,-1]]))+np.kron(np.eye(q+1),np.array([[1,-1],[-1,-1]]))
def hada(n):
    from scipy.linalg import hadamard
    if n&(n-1)==0:H=hadamard(n)
    elif n==896:H=np.kron(paley2(13),hadamard(32))
    elif n==4864:H=np.kron(paley2(37),hadamard(64))
    else:raise ValueError(n)
    H=H.astype('f4');return H/np.float32(np.sqrt(n))
def rota2(R,C,seed=7):
    g=np.random.default_rng(seed);U=hada(R)*g.choice([-1,1],R).astype('f4');Vv=hada(C)*g.choice([-1,1],C).astype('f4');return U,Vv  # W~=U W V'
def ldlq(W,H,cuant,bl,amort=.01):
    """Retroalimentacion por bloques (BlockLDLQ de QuIP#): tr(E H E')=sum ||(E L)_c||_Dc. cuant(X)->Xq por bloque de columnas."""
    from scipy.linalg import solve_triangular
    C=H.shape[0];Hd=H.astype('f8')+amort*np.trace(H)/C*np.eye(C);K=np.linalg.cholesky(Hd);L=np.empty((C,C),'f4')
    for c in range(0,C,bl):L[:,c:c+bl]=solve_triangular(K[c:c+bl,c:c+bl].T,K[:,c:c+bl].T,lower=False).T if False else K[:,c:c+bl]@np.linalg.inv(K[c:c+bl,c:c+bl])
    E=np.zeros_like(W);Y=np.empty_like(W)
    for c in range(C-bl,-1,-bl):
        X=W[:,c:c+bl]+(E[:,c+bl:]@L[c+bl:,c:c+bl] if c+bl<C else 0);Y[:,c:c+bl]=cuant(f4(X));E[:,c:c+bl]=W[:,c:c+bl]-Y[:,c:c+bl]
    return Y
