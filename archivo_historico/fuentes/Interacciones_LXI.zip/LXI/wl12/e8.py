import numpy as np,lattice,entropy as rans,struct
from scipy.linalg import cholesky,solve_triangular
def factor(x,damp=.02):
    # H=U U' where U is upper triangular. Each causal block uses earlier errors.
    H=(x.T@x)/len(x)
    s=np.diag(H).copy()
    H.flat[::len(H)+1]+=damp*np.mean(s)
    U=cholesky(H[::-1,::-1],lower=True,check_finite=False)[::-1,::-1].copy()
    del H
    d=len(U)
    diag=np.stack([U[i:i+8,i:i+8] for i in range(0,d,8)])
    imp=np.sqrt((diag*diag).sum(-1)).reshape(-1)
    scale=np.clip(imp/np.median(imp),.10,10).astype('f2').astype('f')
    U/=scale[:,None]
    diag/=scale.reshape(-1,8,1)
    inv=np.linalg.inv(diag)
    # F=U times inverse of its block diagonal. Only upper triangle needed.
    F=U # overwrite one disjoint column stripe at a time
    plans=[]
    for i in range(0,d,128):
        b=min(128,d-i);sl=slice(i,i+b)
        piece=U[:i+b,sl].reshape(i+b,-1,8).transpose(1,0,2)
        F[:i+b,sl]=(piece@inv[i//8:(i+b)//8]).transpose(1,0,2).reshape(i+b,b)
        f=F[sl,sl].copy()
        for k in range(0,b,8):f[k:k+8,k:k+8]=np.eye(8)
        T=np.eye(b,dtype='f')-solve_triangular(f,np.eye(b,dtype='f'),lower=False,unit_diagonal=True,check_finite=False)
        plans.append((i,sl,T))
    return scale,F,plans
def points(x,plan):
    if plan is None:return lattice.quant(x)
    scale,F,plans=plan
    e=np.empty_like(x)
    sym=np.empty(x.shape,'i2');y=np.empty_like(x)
    for i,sl,T in plans:
        a=x[:,sl].copy()
        if i:
            ext=e[:,:i]@F[:i,sl]
            a+=ext-ext@T
        y[:,sl],sym[:,sl]=lattice.feedback(a,T)
        e[:,sl]=x[:,sl]-y[:,sl]
    return y,sym
def matrix(w,plan,limit,center=False):
    m,d=w.shape
    scale=plan[0] if plan else np.ones(d,'f')
    mu=w.mean(0).astype('<f2').astype('f') if center else np.zeros(d,'f')
    base=(w-mu)*scale
    rms=np.sqrt((base*base).mean(1,keepdims=True)).clip(1.e-7)
    # Entropy pilot; budget verified by serialization, independent of approximation.
    pay=limit-2*(m+d*(1+int(center)))-4
    target=8*pay/w.size
    g=2**(target-2.057)
    sample=base[::max(1,m//128)]/rms[::max(1,m//128)]
    for j in range(2):
        sy=lattice.quant(sample*g)[1]
        cnt=np.bincount(sy.reshape(-1).astype('i')+32768)
        prob=cnt[cnt>0]/sy.size
        ent=-(prob*np.log2(prob)).sum()
        g*=2**(target-ent-.025)
    prefix=struct.pack('<I',int(center))+scale.astype('<f2').tobytes()+(mu.astype('<f2').tobytes() if center else b'')
    for it in range(10):
        row=(rms/g).clip(1.e-7).astype('<f2')
        y,sym=points(base/row.astype('f'),plan)
        raw=rans.encode(sym.reshape(-1,1))
        if len(raw)<=pay:
            assert np.array_equal(sym,rans.decode(raw).reshape(m,d))
            assert np.array_equal(y,lattice.decode(sym))
            break
        g*=2**(target-8*len(raw)/w.size-.025)
    else: raise ValueError('rate infeasible')
    return prefix+row.tobytes()+raw,it
def recover(data,shape):
    m,d=shape
    cent=struct.unpack_from('<I',data)[0]
    assert cent in (0,1)
    end=(cent+1)*d+m
    coeff=np.frombuffer(data,'<f2',end,4).astype('f')
    scale=coeff[:d]
    mu=coeff[d:2*d] if cent else 0
    row=coeff[-m:]
    sym=rans.decode(memoryview(data)[4+2*end:],max_elements=m*d).reshape(shape)
    q=lattice.decode(sym)
    del sym
    q*=row[:,None];q/=scale;q+=mu
    return q

