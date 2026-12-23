import numpy as np
from itertools import combinations
rng=np.random.default_rng(42)
k=8; n=64; m=128; T=10000
pairs=list(combinations(range(k),2))
def features(x,degree):
 return np.column_stack([np.ones(len(x),dtype=np.uint8),x]+([x[:,i]*x[:,j] for i,j in pairs] if degree==2 else []))
def fit(A,B):
 A=np.column_stack([A,B]).copy(); p=A.shape[1]-B.shape[1]; r=0; piv=[]
 for j in range(p):
  ids=np.flatnonzero(A[r:,j]);
  if not len(ids): continue
  s=r+ids[0]; A[[r,s]]=A[[s,r]]; mask=A[:,j].astype(bool); mask[r]=False; A[mask]^=A[r]; piv.append(j); r+=1
 if A[r:,p:].any(): return None
 W=np.zeros((p,B.shape[1]),dtype=np.uint8); W[piv]=A[:r,p:]; return W
W=rng.integers(0,2,(37,n-k),dtype=np.uint8)
def sample(t):
 x=rng.integers(0,2,(t,k),dtype=np.uint8); return x,(features(x,2)@W)%2
x,y=sample(m); v,z=sample(256); a,b=sample(T)
for d in [1,2]:
 w=fit(features(x,d),y)
 if w is None: print('degree',d,'inconsistent'); continue
 err=np.count_nonzero((features(v,d)@w)%2!=z); print('degree',d,'validation bit errors',err)
 if err==0: break
pred=(features(a,d)@w)%2
print('test bit errors',np.count_nonzero(pred!=b),'state errors',np.count_nonzero(np.any(pred!=b,axis=1)))
# Persistent single output fault; independently sample q distinct output coordinates per state.
for q in [1,4,8,16]:
 hit=np.array([0 in rng.choice(n-k,q,replace=False) for _ in range(T)])
 cost=(m+256)*n+T*(k+q); base=(m+256+T)*n
 print('audit',q,'detection',hit.mean(),'theory',q/(n-k),'saving',1-cost/base)
print('no audit saving',1-((m+256)*n+T*k)/((m+256+T)*n))
# Deterministic rotating audit: persistent fixed-coordinate fault is found within ceil(56/q) states.
for q in [1,4,8,16]:
 delays=[]
 for fault in range(n-k):
  for start in range(n-k):
   for t in range(1, n-k+1):
    if fault in [(start+(t-1)*q+j)%(n-k) for j in range(q)]:
     delays.append(t); break
 print('rotating',q,'max delay',max(delays),'mean',np.mean(delays))
