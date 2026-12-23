import numpy as np
from itertools import combinations
rng=np.random.default_rng(42)
n=32;k=6;m=256;T=5000;q=4
# Hidden independent coordinates, with duplicates excluded by construction.
terms=[s for d in range(4) for s in combinations(range(k),d)]
def feat(x,d):
 return np.column_stack([np.prod(x[:,s],axis=1,dtype=np.uint8) if s else np.ones(len(x),dtype=np.uint8) for s in terms if len(s)<=d])
W=rng.integers(0,2,(len(terms),n-k),dtype=np.uint8); W2=W.copy(); W2[-1,0]^=1
perm=rng.permutation(n)
def sample(t,w):
 x=rng.integers(0,2,(t,k),dtype=np.uint8);return np.column_stack([x,feat(x,3)@w%2])[:,perm]
def fit(A,B):
 p=A.shape[1]; M=np.column_stack([A,B]).copy();r=0; piv=[]
 for j in range(p):
  ids=np.flatnonzero(M[r:,j]);
  if not len(ids):continue
  s=r+ids[0];M[[r,s]]=M[[s,r]];mask=M[:,j].astype(bool);mask[r]=False;M[mask]^=M[r];piv.append(j);r+=1
 if M[r:,p:].any():return None
 C=np.zeros((p,B.shape[1]),dtype=np.uint8);C[piv]=M[:r,p:];return C
# Discover inputs by testing which columns are balanced and jointly independent with current subset.
# For this synthetic generator, exact full truth-table intervention is not available; use empirical entropy.
def discover(D):
 chosen=[]
 for _ in range(k):
  scores=[]
  for j in range(n):
   if j in chosen:continue
   a=D[:,chosen+[j]]; ids=a@ (2**np.arange(a.shape[1]));p=np.bincount(ids,minlength=2**a.shape[1])/len(a);p=p[p>0];scores.append((-np.sum(p*np.log2(p)),j))
  chosen.append(max(scores)[1])
 return chosen
# Search random candidate subsets, plus entropy proposal. Fit on full observed states; validate independently.
def learn(D,V,attempts=15000):
 # Identify candidate coordinates using low degree pairwise correlations is not reliable for random cubic functions.
 # Enumerate candidate subsets with a known upper bound on dimension; random search is deliberately bounded.
 for a in range(attempts):
  cols=discover(D) if a==0 else sorted(rng.choice(n,k,replace=False))
  if len(np.unique(D[:,cols],axis=0))<60:continue
  for d in (1,2,3):
   C=fit(feat(D[:,cols],d),D)
   if C is not None and np.array_equal(feat(V[:,cols],d)@C%2,V):return cols,d,C,a+1
 return None
D=sample(m,W);V=sample(m,W)
import time
start=time.time(); result=learn(D,V,3000)
print('blind search',None if result is None else (result[0],result[1],result[3]),'seconds',time.time()-start)
# Controlled baseline with true coordinates disclosed, to isolate recovery from discovery.
cols=[int(np.where(perm==i)[0][0]) for i in range(k)]
for d in (1,2,3):
 C=fit(feat(D[:,cols],d),D)
 if C is not None and np.array_equal(feat(V[:,cols],d)@C%2,V):break
A=sample(T,W); print('controlled degree',d,'errors',np.any(feat(A[:,cols],d)@C%2!=A,axis=1).sum())
B=sample(T,W2); out=[i for i in range(n) if i not in cols]; detected=None
for t in range(T):
 audit=[out[(t*q+j)%len(out)] for j in range(q)]
 if np.any((feat(B[t:t+1,cols],d)@C%2)[0,audit]!=B[t,audit]):detected=t+1;break
D2=sample(m,W2);V2=sample(m,W2);C2=fit(feat(D2[:,cols],d),D2);print('change detection',detected,'relearn validation errors',np.any(feat(V2[:,cols],d)@C2%2!=V2,axis=1).sum(),'future errors',np.any(feat(B[:,cols],d)@C2%2!=B,axis=1).sum())
