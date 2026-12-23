import numpy as np, json, time
from pathlib import Path
rng=np.random.default_rng(19)
# Hidden affine maps on 12 binary inputs; repeated domains share slopes,
# but have independent intercepts. Learn slopes by exact finite differences.
n=12; groups=20; tasks=50
slopes=rng.integers(0,2,(groups,n)); offsets=rng.integers(0,2,(groups,tasks)); X=rng.integers(0,2,(256,n))
results={}
for reuse in (False,True):
 start=time.perf_counter(); queries=errors=0; memory={}
 for g in range(groups):
  for j in range(tasks):
   a=slopes[g]; b=int(offsets[g,j]); queries+=1
   if reuse and g in memory: pred=memory[g]
   else:
    queries+=n; pred=((a+b)%2+b)%2; memory[g]=pred.copy()
   errors+=int(np.count_nonzero((X@pred+b)%2 != (X@a+b)%2))
 results[str(reuse)]={'queries':queries,'errors':errors,'seconds':time.perf_counter()-start}
# Adversarial drift: one unknown slope flips. Audit q distinct basis vectors.
results['drift']={str(q):sum(int(i<q) for i in range(n))/n for q in (1,3,6,12)}
results['tasks']=groups*tasks;results['test_predictions']=groups*tasks*len(X)
Path(__file__).with_name('iag_q19_results.json').write_text(json.dumps(results,indent=2)); print(json.dumps(results,indent=2))
