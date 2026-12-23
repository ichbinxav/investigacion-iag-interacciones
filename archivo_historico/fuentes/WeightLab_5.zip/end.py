from pathlib import Path
exec(Path('kv.py').read_text().split('rng=')[0])
def mod(q,k):
 if mode=='fp':return k
 L=16 if mode=='four' else 4
 t=k[:,:,:112].astype(float);c=t.min(2,keepdims=True).astype('f2').astype(float)
 s=(np.ptp(t,axis=2,keepdims=True)/(L-1)).astype('f2').astype(float)
 z=np.rint((t-c)/s).clip(0,L-1).astype(int)
 if mode=='exact':
    for u,h in np.ndindex(z.shape[:2]):
        v=q[u,h,111].astype(float)/8;p=np.exp(log_softmax(t[u,h]@v));r=v*s[u,h,0];x=z[u,h];b=x@r
        for j in np.argsort(-abs(r)):
            b-=r[j]*x[:,j];x[:,j]=solve(b,r[j],p,L);b+=r[j]*x[:,j]
 bits=int(np.log2(L));packed=np.packbits((z[...,None]>>np.arange(bits))&1)
 zz=np.unpackbits(packed).reshape(*z.shape,bits)@(1<<np.arange(bits))
 assert np.array_equal(zz,z)
 out=k.copy();out[:,:,:112]=zz*s+c
 return out
exec(Path('model.py').read_text().split("if __name__")[0].replace('a=rot(q)@rot(h).swapaxes','a=rot(q)@(mod(rot(q),rot(h)) if l==5 else rot(h)).swapaxes'))
m=Model(70,'fp');ids=np.load('test.npy')
loss=[]
for mode in ('fp','four','two','exact'):
 x=np.concatenate([m.hidden(b).reshape(len(b),128,512)[:,112:].copy() for b in np.array_split(ids,24)]).reshape(-1,512)
 y=ids[:,113:].ravel();den=np.full(len(y),-np.inf);truth=np.zeros(len(y))
 for i,w in m.stream('embed_out.weight'):
    r=x@w.T;den=np.logaddexp(den,logsumexp(r,1));sel=(y>=i)&(y<i+len(w));truth[sel]=r[sel,y[sel]-i]
 loss.append((den-truth).reshape(24,-1));print(mode,np.exp(loss[-1].mean()),flush=True)
np.save('end.npy',np.array(loss));idx=np.random.default_rng(42).integers(24,size=(20000,24))
for j in [2,1]:
 d=(loss[3]-loss[j]).mean(1);print(j,100*np.expm1(d.mean()),np.percentile(100*np.expm1(d[idx].mean(1)),[2.5,97.5]))
