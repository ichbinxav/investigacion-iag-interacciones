"""Portable WL25 variant for variable-width tiles. Scale stored as log2 in [-16,8)."""
from scan import patterns
from codec import encode,decode
import numpy as np
def decode_tile(o,b,n):
 a=o[:,:2].copy().view('<u2').ravel()
 i=a%n
 scale=np.where(a//n==0,0,np.exp2((a.astype('i4')//n-1)*24/(65536//n-2)-16)).astype('f')
 x=o.copy();x[:,:2]=np.ones(len(o),'<f2').view('u1').reshape(-1,2)
 return decode(x,b)*scale[:,None]*patterns[i]
def tile(x,b,n):
 assert n in (1,4,16,32,64,128,256)
 x=np.asarray(x,'f').reshape(-1,128)
 loss=np.full(len(x),np.inf)
 for i,s in enumerate(patterns[:n]):
  y,o=encode(x*s,b)
  scale=o[:,:2].copy().view('<f2').ravel().astype('f')
  index=np.clip(np.rint((np.log2(scale.clip(2**-16))+16)*(65536//n-2)/24)+1,1,65536//n-1)
  index[scale==0]=0
  o[:,:2]=(index.astype('i4')*n+i).astype('<u2').view('u1').reshape(-1,2)
  est=decode_tile(o,b,n)
  ds=((est-x)**2).sum(1)
  if i==0:best=o.copy()
  keep=ds<loss;loss[keep]=ds[keep];best[keep]=o[keep]
 return decode_tile(best,b,n),best
if __name__=='__main__':
 x=np.random.default_rng(25).normal(0,.02,(32,128)).astype('f');x[0]=0
 for b in (2,3,4):
  prev=1.
  for n in (1,4,16,32,64,128,256):
   v,o=tile(x,b,n);z=decode_tile(np.frombuffer(o.tobytes(),'u1').reshape(len(x),-1),b,n)
   assert np.array_equal(v,z) and np.isfinite(z).all() and (z[0]==0).all() and o.nbytes==len(x)*(16*b+2)
   print(b,n,float(np.mean((v-x)**2)))
