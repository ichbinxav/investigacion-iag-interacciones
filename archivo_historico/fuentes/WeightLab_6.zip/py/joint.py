import numpy as np,json,itertools
from scipy.special import log_softmax
def solve(b,a,p,L,lamb=0,base=None):
 n=len(b)
 if base is None:base=np.zeros(n,int)
 if a==0:return base.copy()
 if a<0:return L-1-solve(b,-a,p,L,lamb,L-1-base)
 i,j=np.indices((n,L-1)).reshape(2,-1)
 gain=a*p[i]-lamb*(2*(j-base[i])+1)
 m=gain>0;i=i[m];j=j[m];gain=gain[m]
 # descending log thresholds, stable order for ties
 o=np.argsort(-(np.log(gain)-b[i]-a*j),kind='stable')
 w=np.exp(log_softmax(b))
 change=np.log1p(np.cumsum((w[i]*np.exp(a*j)*np.expm1(a))[o]))-np.cumsum(gain[o])
 t=np.argmin(np.r_[0.,change])
 return np.bincount(i[o[:t]],minlength=n)
from model import Model,logsumexp
def mod(q,k,l):
 if mode=='fp':return k
 L=16 if mode=='four' else 4
 t=k[:,:,:112].astype(float);c=t.min(2,keepdims=True).astype('f2').astype(float)
 s=(np.ptp(t,axis=2,keepdims=True)/(L-1)).astype('f2').astype(float)
 s=np.maximum(s,2.**-24)
 z=np.rint((t-c)/s).clip(0,L-1).astype(int)
 if mode=='exact' or (mode=='last' and l==5):
    for u,h in np.ndindex(z.shape[:2]):
        v=q[u,h,111].astype(float)/8;p=np.exp(log_softmax(t[u,h]@v));r=v*s[u,h,0];x=z[u,h];b=x@r
        for j in np.argsort(-abs(r)):
            b-=r[j]*x[:,j];x[:,j]=solve(b,r[j],p,L);b+=r[j]*x[:,j]
 bits=int(np.log2(L));packed=np.packbits((z[...,None]>>np.arange(bits))&1)
 zz=np.unpackbits(packed).reshape(*z.shape,bits)@(1<<np.arange(bits))
 assert np.array_equal(zz,z)
 out=k.copy();out[:,:,:112]=zz*s+c
 return out
ids=np.load('hold.npy')[::4]
m=Model(70,'c124')
m.cache_transform=mod
loss=[]
for mode in ('fp','four','two','exact','last'):
 x=m.hidden(ids).reshape(len(ids),128,512)[:,112:].copy().reshape(-1,512)
 y=m.mapping[ids[:,113:].ravel()]
 den=np.full(len(y),-np.inf);truth=np.zeros(len(y))
 for i,w in m.stream('embed_out.weight'):
    r=x@w.T;den=np.logaddexp(den,logsumexp(r,1));sel=(y>=i)&(y<i+len(w));truth[sel]=r[sel,y[sel]-i]
 loss.append((den-truth).reshape(len(ids),-1));print(mode,np.exp(loss[-1].mean()),flush=True)
 if mode=='fp':
    assert np.max(abs(loss[-1]-np.load('c124_hold.npy')[:-512,0].reshape(-1,128)[::4,112:]))<.001
np.save('joint.npy',np.array(loss))
