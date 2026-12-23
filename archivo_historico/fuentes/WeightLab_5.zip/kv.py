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
rng=np.random.default_rng(42)
gaps=[]
for _ in range(150):
 n=5;L=[2,4][_ % 2];b=rng.normal(size=n);p=np.exp(log_softmax(rng.normal(size=n)));a=rng.normal()
 if _%7==0:b*=0;p[:]=.2
 if _%11==0:a=0
 base=rng.integers(L,size=n);lam=[0,.001,.1][_ % 3]
 def loss(x):return -log_softmax(b+a*x,axis=-1)@p+lam*((x-base)**2).sum(-1)
 gaps.append(float(loss(solve(b,a,p,L,lam,base))-loss(np.array(list(itertools.product(range(L),repeat=n)))).min()))
assert max(gaps)<1e-10
print(max(gaps),flush=True)
from model import Model
m=Model(70,'fp');data=[]
def hook(k,w,x):
 if k.endswith('query_key_value.weight'):data.append((x@w.T+m.weight(k.replace('weight','bias'))).reshape(4,128,8,3,64).transpose(3,0,2,1,4))
 return w
m.hidden(np.load('new.npy')[:4],hook)
ang=np.tile(np.arange(128)[:,None]*10000**(-np.arange(8)/8),(1,2)).astype('f')
def rot(q):
 a=q[...,:16];return np.concatenate([a*np.cos(ang)+np.concatenate([-a[...,8:],a[...,:8]],-1)*np.sin(ang),q[...,16:]],-1)
out=[]
for l in (0,2,5):
 Q,K,V=data[l]
 for u in range(4):
  for h in range(8):
   q=rot(Q[u,h])[111:].astype(float)/8;k=rot(K[u,h])[:112].astype(float);v=V[u,h,:112].astype(float)
   lp=log_softmax(q@k.T,axis=1);p=np.exp(lp);s=(np.ptp(k,axis=0)/3).astype('<f2');step=s.astype(float)
   x=np.rint((k-k.min(0))/step).clip(0,3).astype(int)
   for lam in (-1,0,0.0001,0.001):
    z=x.copy();r=q[0]*step;b=z@r
    if lam>=0:
     for j in np.argsort(-abs(r)):
      b-=z[:,j]*r[j];z[:,j]=solve(b,r[j],p[0],4,lam,x[:,j]);b+=z[:,j]*r[j]
    wire=np.packbits(((z[...,None]>>np.arange(2))&1)).tobytes()+s.tobytes()
    zz=np.unpackbits(np.frombuffer(wire[:-128],np.uint8)).reshape(112,64,2)@[1,2]
    assert np.array_equal(zz,z) and len(wire)==1920
    ll=log_softmax(q@(zz*np.frombuffer(wire[-128:],'<f2')).T,axis=1)
    kl=(p*(lp-ll)).sum(1);err=((np.exp(ll)-p)@v)
    out.append([l,u,h,lam,kl[0],kl[1:].mean(),np.linalg.norm(err[1:])/np.linalg.norm(p[1:]@v),np.mean(z!=x)])
a=np.array(out);np.savetxt('kv.csv',a,delimiter=',',header='layer,window,head,lambda,kl0,kl_future,relative_output_error,changed')
d={str(f):a[a[:,3]==f,4:].mean(0).tolist() for f in np.unique(a[:,3])}
d['max_gap']=max(gaps);print(d);json.dump(d,open('kv.json','w'))
