import numpy as np
from itertools import combinations
rng=np.random.default_rng(42)
def features(x,d):
 return np.column_stack([np.ones(len(x),dtype=np.uint8)]+[np.prod(x[:,s],axis=1,dtype=np.uint8) for j in range(1,d+1) for s in combinations(range(x.shape[1]),j)])
def solve(a,b):
 a=np.concatenate([a,b],axis=1).copy(); n=a.shape[1]-b.shape[1]; r=0; piv=[]
 for j in range(n):
  p=np.flatnonzero(a[r:,j]);
  if not len(p):continue
  p=p[0]+r;a[[r,p]]=a[[p,r]]; mask=a[:,j].astype(bool);mask[r]=False;a[mask]^=a[r];piv.append(j);r+=1
  if r==len(a):break
 if np.any(a[r:,n:]):return None,r
 w=np.zeros((n,b.shape[1]),dtype=np.uint8);w[piv]=a[:r,n:];return w,r
k=16;n=64;m=256;t=10000
x=rng.integers(0,2,(m+t,k),dtype=np.uint8); f=features(x,2); w=rng.integers(0,2,(f.shape[1],n-k),dtype=np.uint8); y=(f@w)%2
for d in [1,2]:
 a=features(x,d);v,r=solve(a[:m],y[:m]); print('degree',d,'rank',r,'features',a.shape[1],'consistent',v is not None)
 if v is not None: print('test state errors',np.any((a[m:]@v)%2!=y[m:],axis=1).sum())
print('cost',m*n+t*k,'baseline',(m+t)*n,'saving',1-(m*n+t*k)/((m+t)*n))
# Bell-state stabilizer identification with exact expectation values
I=np.eye(2);X=np.array([[0,1],[1,0]]);Z=np.diag([1,-1]); states=np.array([[1,0,0,1],[1,0,0,-1],[0,1,1,0],[0,1,-1,0]])/np.sqrt(2)
for s in states: print('Bell signature',round(s@np.kron(X,X)@s),round(s@np.kron(Z,Z)@s))
