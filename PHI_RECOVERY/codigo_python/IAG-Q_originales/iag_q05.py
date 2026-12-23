import numpy as np
from itertools import combinations
rng=np.random.default_rng(42)
n=32;k=6
z=((np.arange(64)[:,None]>>np.arange(k))&1).astype(np.uint8)
F=np.column_stack([np.ones(64,dtype=np.uint8)]+[np.prod(z[:,s],axis=1) for d in range(1,4) for s in combinations(range(k),d)])
for trial in range(100):
 X=np.column_stack((z,(F@rng.integers(0,2,(F.shape[1],26),dtype=np.uint8))%2)); X=X[:,rng.permutation(n)]
 # Greedy separation of distinct observed states; no knowledge of original inputs.
 a,b=np.triu_indices(64,1); diff=X[a]!=X[b]; live=np.ones(len(a),bool); chosen=[]
 while live.any():
  scores=diff[live].sum(axis=0); j=int(scores.argmax()); chosen.append(j);live &= ~diff[:,j]
 # certificate for all observed states
 assert len(np.unique(X[:,chosen],axis=0))==64
 if trial==0: sizes=[]
 sizes.append(len(chosen))
print('trials',len(sizes),'mean',np.mean(sizes),'histogram',np.unique(sizes,return_counts=True),'max',max(sizes))
