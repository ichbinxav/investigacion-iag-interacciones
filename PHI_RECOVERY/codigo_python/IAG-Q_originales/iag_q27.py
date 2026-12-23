import numpy as np
from itertools import permutations
from time import perf_counter
rng=np.random.default_rng(27)
# Discover a change of basis from observed commuting linear dynamics.
# Training: two operators with a shared hidden orthogonal eigenbasis.
# Test: new operators, recover from diagonal measurements in learned basis.
n=32; trials=30; tasks=20
errors=[]; residual=[]; costs=[]; times=[]
for _ in range(trials):
 Q,_=np.linalg.qr(rng.normal(size=(n,n)))
 A=Q@np.diag(rng.uniform(-2,2,n))@Q.T
 B=Q@np.diag(rng.normal(size=n))@Q.T
 start=perf_counter(); _,U=np.linalg.eigh(A)
 residual.append(np.linalg.norm(U.T@B@U-np.diag(np.diag(U.T@B@U)))/np.linalg.norm(B))
 for j in range(tasks):
  C=Q@np.diag(rng.normal(size=n))@Q.T
  d=np.einsum('ij,ij->j',U,C@U)
  pred=(U*d)@U.T
  errors.append(np.linalg.norm(pred-C)/np.linalg.norm(C))
 times.append(perf_counter()-start)
 # symmetric matrix entry measurements vs directional quadratic measurements
 costs.append((tasks*n*(n+1)//2,2*n*(n+1)//2+tasks*n))
# Negative control: independent basis
 V,_=np.linalg.qr(rng.normal(size=(n,n)))
 C=V@np.diag(rng.normal(size=n))@V.T
 pred=(U*np.einsum('ij,ij->j',U,C@U))@U.T
print('tasks',len(errors),'max relative error',max(errors),'max validation residual',max(residual),'costs',costs[0],'seconds',sum(times))
print('negative control relative error',np.linalg.norm(pred-C)/np.linalg.norm(C))
