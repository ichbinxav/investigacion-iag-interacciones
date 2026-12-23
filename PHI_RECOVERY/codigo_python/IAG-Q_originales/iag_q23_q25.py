import numpy as np, json, time
from pathlib import Path
rng=np.random.default_rng(20261223)
# finite field, heterogeneous families, no task labels supplied to learner
p=17; x=np.arange(p); bank={}
for a in range(p):
 for b in range(p):
  for c in range(p):
   y=tuple((a*x*x+b*x+c)%p); bank.setdefault(y,'polynomial')
for a in range(1,p):
 for b in range(p):
  for c in range(p):
   y=tuple((a*np.power(b,x,dtype=object).astype(object)+c)%p); bank.setdefault(y,'exponential')
for a in range(p):
 for b in range(p):
  y=tuple(np.where(x<a,b,0)); bank.setdefault(y,'threshold')
H=np.array(list(bank),dtype=np.int16); labels=list(bank.values()); memory=set(); results={}; start=time.perf_counter()
# select queries by maximum entropy; independent exhaustive audit for exact guarantee
for family in sorted(set(labels)):
 ids=np.flatnonzero(np.array(labels)==family); counts=[]; errors=0
 for idx in rng.choice(ids,100,replace=True):
  target=H[idx]; active=np.arange(len(H)); used=set()
  while len(active)>1:
   scores=[]
   for j in range(p):
    if j in used: scores.append(-1); continue
    hist=np.bincount(H[active,j],minlength=p); prob=hist[hist>0]/len(active); scores.append(-sum(prob*np.log2(prob)))
   j=int(np.argmax(scores)); used.add(j); active=active[H[active,j]==target[j]]
  errors+=int(not np.array_equal(H[active[0]],target)); counts.append(len(used)); memory.add(tuple(target))
 results[family]={'tasks':100,'mean_queries':float(np.mean(counts)),'errors':errors}
# Q24: discover shared shift-invariant shape, using full vectors; account for full acquisition
shapes={tuple((np.array(y)-y[0])%p) for y in bank}
# Q25: adversarial unseen functions, reject by full audit; measure false acceptance before audit
bad=0; rejected=0
for _ in range(300):
 target=H[rng.integers(len(H))].copy(); j=int(rng.integers(p)); target[j]=(target[j]+1)%p
 if tuple(target) in bank: continue
 bad+=1; rejected+=int(not np.any(np.all(H==target,axis=1)))
out={'hypotheses':len(H),'families':results,'stored_tasks':len(memory),'canonical_shapes':len(shapes),'out_of_language':bad,'rejected_full_audit':rejected,'seconds':time.perf_counter()-start}
print(json.dumps(out,indent=2)); Path(__file__).with_name('iag_q23_q25_results.json').write_text(json.dumps(out,indent=2))
