import numpy as np
import gc,ctypes
from scipy.special import logsumexp
def trim():
 gc.collect();ctypes.CDLL(None).malloc_trim(0)
def objective(s,h,ids,teacher=None,th=None,grad=False):
 """Exact NLL or KL p||q, with streamed normalizers and head VJP. Teacher weights ordered by original ID."""
 y=s.mapping[ids[:,1:].ravel()]
 x=h.reshape(-1,s.d);N=len(x)
 ds=np.full(N,-np.inf);truth=np.zeros(N);best=ds.copy();pred=np.zeros(N,int)
 if teacher is not None:
  xt=th.reshape(-1,teacher.shape[1]);dt=np.full(N,-np.inf)
  # cache teacher rows in student order using caller's predecoded matrix
  for i in range(0,s.V,1024):
   a=xt@teacher[i:i+1024].astype('f').T;dt=np.logaddexp(dt,logsumexp(a,1))
 for i,w in s.head():
  z=x@w.T;ds=np.logaddexp(ds,logsumexp(z,1))
  sel=(y>=i)&(y<i+len(w));truth[sel]=z[sel,y[sel]-i];mx=z.max(1);pred=np.where(mx>best,z.argmax(1)+i,pred);best=np.maximum(best,mx)
 losses=(ds-truth).reshape(ids.shape[0],-1)
 if not grad:return losses,(pred==y).reshape(ids.shape[0],-1)
 dx=np.zeros_like(x);kl=np.zeros(N)
 for i,w in s.head():
  zz=x@w.T;q=np.exp(zz-ds[:,None]).astype('f')
  if teacher is not None:
   a=xt@teacher[i:i+len(w)].astype('f').T
   p=np.exp(a-dt[:,None]).astype('f')
   kl+=np.sum(p*(a-dt[:,None]-zz+ds[:,None]),axis=1);q-=p
  else:
   sel=(y>=i)&(y<i+len(w));q[sel,y[sel]-i]-=1
  dx+=q@w
 return float(kl.mean() if teacher is not None else losses.mean()),dx.reshape(h.shape),losses
