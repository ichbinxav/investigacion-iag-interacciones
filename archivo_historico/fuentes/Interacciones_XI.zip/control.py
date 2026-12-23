"""Compare every subset certificate against label enumeration for unions of orders."""
import numpy as np
from itertools import product
def trial(n,Z,R):
 Y=np.array(list(product((0,1),repeat=n)),dtype='i1')
 masks=Y.astype(int)@(2**np.arange(n))
 A=(Z[:,None,:]-R[:,None,None]);B=(Z[:,None,:]+R[:,None,None])
 q=np.max(np.where(Y==0,A,-999),axis=2);p=np.min(np.where(Y==1,B,999),axis=2)
 ok=q<p
 total=0;labels=0;extra=0
 for i in np.flatnonzero(ok.any(axis=0)):
  y=Y[i];valid=ok[:,i];families=np.flatnonzero(valid)
  # Unavoidable set for all compatible scores
  z=Z[valid];d=R[valid,None];pos=p[valid,i,None];neg=q[valid,i,None]
  M=np.any(np.where(y==0,z+d>neg,z-d<pos),axis=0)
  possible=np.all(Y[:,M]==1,axis=1)
  for j in np.flatnonzero(~valid):
   q0=np.where((Y==1)&(y==0),Z[j]-R[j],-999).max(axis=1)
   p0=np.where((Y==1)&(y==1),Z[j]+R[j],999).min(axis=1)
   possible&=q0>=p0
  competitors=masks[ok.any(axis=0)&(masks!=masks[i])]^masks[i]
  # Sufficient iff at least one disclosed label differs with each other feasible full assignment
  brute=np.all((masks[:,None]&competitors)!=0,axis=1)
  assert np.array_equal(possible,brute)
  labels+=1;total+=len(Y);extra+=int(Y[brute].sum(axis=1).min()>M.sum())
 return [labels,total,extra]
rng=np.random.default_rng(413)
counts=np.zeros(3,dtype='i8')
for n in range(1,8):
 for j in range(60):
  k=int(rng.integers(1,6))
  counts+=trial(n,rng.integers(-8,9,size=(k,n)),rng.integers(1,4,size=k))
print('families',420,'realizable targets, subsets checked, targets needing extra witnesses',*counts)

