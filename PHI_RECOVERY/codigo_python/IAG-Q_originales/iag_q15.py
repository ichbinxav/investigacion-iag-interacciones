import numpy as np, json, time
from itertools import combinations
rng=np.random.default_rng(42)
n=8; X=((np.arange(2**n)[:,None]>>np.arange(n))&1).astype(np.uint8)
terms=[s for d in range(4) for s in combinations(range(n),d)]
F=np.stack([X[:,s].prod(axis=1) if s else np.ones(len(X),dtype=np.uint8) for s in terms],axis=1).astype(np.uint8)
def fit(A,b):
 a=np.column_stack((A,b)).copy(); r=0; piv=[]
 for j in range(A.shape[1]):
  p=np.flatnonzero(a[r:,j]);
  if not len(p): continue
  p=p[0]+r; a[[r,p]]=a[[p,r]]; mask=a[:,j].astype(bool); mask[r]=False; a[mask]^=a[r]; piv.append(j); r+=1
 if np.any(a[r:,-1]): return None,r
 c=np.zeros(A.shape[1],dtype=np.uint8); c[piv]=a[:r,-1]; return c,r
# independent random training order; expand degree on contradiction; certify full rank
results=[]; start=time.perf_counter()
for degree in [1,2,3]:
 for trial in range(30):
  m=sum(len(s)<=degree for s in terms); c=rng.integers(0,2,m,dtype=np.uint8); c[-1]=1; y=(F[:,:m]@c)%2
  order=rng.permutation(len(X)); used=0; chosen=None
  for d in range(1,4):
   p=sum(len(s)<=d for s in terms)
   while used<len(X):
    used=min(len(X),max(used+1,p+8)); idx=order[:used]; co,rank=fit(F[idx,:p],y[idx]);
    if co is None: break
    if rank==p:
     # audit 8 fresh observations before accepting
     audit=order[used:used+8]; used+=len(audit)
     if np.any((F[audit,:p]@co)%2!=y[audit]): break
     chosen=d; pred=(F[:,:p]@co)%2; break
   if chosen is not None: break
  results.append(dict(degree=degree,chosen=chosen,queries=used,errors=int(np.sum(pred!=y)) if chosen else 256))
out={str(d):dict(trials=30,correct=sum(r['errors']==0 for r in results if r['degree']==d),mean_queries=float(np.mean([r['queries'] for r in results if r['degree']==d])),correct_degree=sum(r['chosen']==d for r in results if r['degree']==d)) for d in [1,2,3]}; out['seconds']=time.perf_counter()-start
print(json.dumps(out,indent=2)); open('/mnt/data/iag_q15_results.json','w').write(json.dumps({'summary':out,'trials':results},indent=2))
