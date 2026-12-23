"""Standalone verifier. Does not read the raw consumption file."""
import numpy as np
from pathlib import Path
z=np.load('certificado.npz',allow_pickle=False)
n,s,q,I,v,gaps=[z[t].astype('i8') for t in ['n','s','q','idx','values','gaps']]
L,w,H=[int(z[k]) for k in ['size','w','H']]
assert np.all((I>=0)&(I<L)) and np.all(v>=0)
assert len(np.unique(np.r_[I,gaps]))==len(I)+len(gaps)
valid=np.ones(L,bool);valid[gaps]=False
assert np.array_equal(n,np.bincount(np.flatnonzero(valid)//w,minlength=len(n)))
for a,b in [(n,np.ones(len(I),dtype='i8')),(s,v),(q,v*v)]:
 np.add.at(a,I//w,-b)
ans=np.zeros(L,dtype=bool);ans[I]=v>=H
for j,(m,u,z) in enumerate(zip(n.tolist(),s.tolist(),q.tolist())):
 if not m:assert u==z==0;continue
 assert min(u,z)>=0 and u*u<=m*z and z<=u*u
 a=m*H-u;b=(m-1)*(m*z-u*u)
 if a>0:assert b<a*a
 else:
  assert b<=a*a
  ans[j*w:(j+1)*w]=True
ans[I]=v>=H;ans[gaps]=False
print('Valid, revealed, peaks, gaps',int(valid.sum()),len(I),int(ans.sum()),len(gaps))
np.savetxt('indices.csv',np.flatnonzero(ans),fmt='%i',header='row_index_from_zero')
