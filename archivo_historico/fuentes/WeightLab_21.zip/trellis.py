"""Experimental proxy, not a model benchmark. Fixed bitstream, existing two-state lattice."""
import numpy as np, json, zipfile, io, sys
from scipy.linalg import hadamard
H=hadamard(128).astype('f')
sign=np.random.default_rng(19).choice([-1,1],128).astype('f')
def decode(z,b,exact=True):
    n=z.shape[0]; S=1<<b; d=3.15 if b==3 else 5.7
    if exact:
        t=z*d+S-.5
    else:
        t=np.clip(np.floor(z*d+S),0,2*S-1)
    r=np.arange(4)
    j=np.clip(np.floor((t[:,:,None]-r+2)/4),0,S//2-1).astype('int16')*4+r
    vals=(j+.5-S)/d
    v=(z[:,:,None]-vals)**2
    back=np.empty((128,n,2),dtype=np.int8); d0=np.zeros(n);d1=np.full(n,1e20)
    for i in range(128):
        b0=d0+v[:,i,0]; b1=d1+v[:,i,2]
        c0=d0+v[:,i,3]; c1=d1+v[:,i,1]
        back[i,:,0]=np.where(b0<=b1,j[:,i,0],j[:,i,2])
        back[i,:,1]=np.where(c0<=c1,j[:,i,3],j[:,i,1])
        d0=np.minimum(b0,b1); d1=np.minimum(c0,c1)
    st=(d1<d0).astype(int); ix=np.arange(n); q=np.empty_like(z)
    for i in range(127,-1,-1):
        k=back[i,ix,st];q[:,i]=(k+.5-S)/d
        st=((k%4==1)|(k%4==2)).astype(int)
    return q
def eval_codec(x,b):
    # Parseval: squared reconstruction error computed in rotated domain.
    a=(x*sign)@H; scale=np.linalg.norm(x,axis=1).astype('f2').astype('f')
    scale=np.where(scale>0,scale,1)
    errors={}; den=np.sum(a*a,axis=1)
    for exact in [False,True]:
        s=scale.copy()
        q=decode(a/s[:,None],b,exact)
        best=np.sum((a-q*s[:,None])**2,axis=1)
        if not exact:
            errors['WL19_rounding']=best;continue
        errors['exact_cosets']=best.copy()
        for i in range(4):
            # Optimal real scale for fixed path then round to the same stored FP16.
            new=(np.sum(a*q,axis=1)/np.maximum(np.sum(q*q,axis=1),1e-20))
            new=np.maximum(new,1e-7).astype('f2').astype('f')
            newq=decode(a/new[:,None],b,True)
            err=np.sum((a-newq*new[:,None])**2,axis=1)
            improve=err<best
            s=np.where(improve,new,s);q=np.where(improve[:,None],newq,q);best=np.minimum(best,err)
        errors['exact_plus_scale']=best
    return {k:float(v.sum()/den.sum()) for k,v in errors.items()}
def main(src):
    rng=np.random.default_rng(2101); n=2048
    groups={
        'normal':rng.normal(size=(n,128)),
        'laplace':rng.laplace(size=(n,128)),
        'heavy_tail':rng.standard_t(3,size=(n,128)),
        'sparse':rng.normal(size=(n,128))*(rng.random((n,128))<.12),
        'correlated':rng.normal(size=(n,1))*.7+rng.normal(size=(n,128))*.3,
    }
    # Real auxiliary parameters, not model matrices: shared residual decoders from
    # WL19, held out by layer. This only tests codec distortion for these tensors.
    z=zipfile.ZipFile(src)
    arrays=[]
    for layer in range(16,28):
        t=np.load(io.BytesIO(z.read(f'learn19_{layer}.npz')))['decoder'].astype('f')
        arrays.append(t.reshape(-1,128))
    pool=np.concatenate(arrays);groups['WL19_aux_decoder_layers16_27']=pool[rng.choice(len(pool),n,replace=False)]
    out={}
    for name,x in groups.items():
        x=np.ascontiguousarray(x,dtype='f')
        out[name]={}
        for b in (3,4):
            r=eval_codec(x,b);r['relative_mse_reduction_pct']=100*(1-r['exact_plus_scale']/r['WL19_rounding'])
            assert r['exact_plus_scale']<=r['exact_cosets']+1e-10
            out[name][str(b)]=r
        print(name,json.dumps(out[name]),flush=True)
    return out
if __name__=='__main__':
    out=main(sys.argv[1])
    with open(sys.argv[2],'w') as f:json.dump(out,f,indent=2)
