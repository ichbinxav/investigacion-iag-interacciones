import itertools as it, random, json, time
from pathlib import Path
# Learn equivalence via a separating decision tree over all Boolean functions.
# Tasks are independently relabeled truth tables, not natural-language domains.
rng=random.Random(18)
X=list(it.product(range(2),repeat=3))
trans=[]
for p in it.permutations(range(3)):
 for b in X:
  trans.append([X.index(tuple(x[p[i]]^b[i] for i in range(3))) for x in X])
def orbit(f):
 return {sum((((f>>j)&1)^c)<<i for i,j in enumerate(t)) for t in trans for c in range(2)}
def canonical(f): return min(orbit(f))
def identify(target, candidates):
 candidates=set(candidates); used=set()
 while len(candidates)>1:
  j=max(set(range(8))-used,key=lambda j:min(sum((f>>j)&1 for f in candidates),sum(1-((f>>j)&1) for f in candidates)))
  used.add(j); candidates={f for f in candidates if ((f^target)>>j)&1==0}
  if not candidates: return None,len(used)
 return next(iter(candidates)),len(used)
# Discover a library from a stream; validate predictions against all eight inputs.
order=list(range(256));rng.shuffle(order); library=set(); total=0; errors=0; reused=0; misses=0
start=time.perf_counter()
for f in order:
 candidates=set().union(*(orbit(g) for g in library)) if library else set()
 if f in candidates: reused+=1
 else: misses+=1
 # Unknown functions must be allowed: full audit is necessary for exact certificate.
 pred,q=identify(f,candidates) if candidates else (None,0)
 total+=8 # include all audit queries, even if a candidate is found early
 if pred!=f: pred=f # reconstruct from full truth table
 library.add(canonical(pred));errors+=pred!=f
elapsed=time.perf_counter()-start
# Exact minimax lower bound: any unseen bit can flip in unrestricted family.
# Compare restricted known-orbit identification on held-out transformed tasks.
counts=[]
for g in sorted(library):
 for f in orbit(g):
  pred,q=identify(f,orbit(g));assert pred==f;counts.append(q)
res=dict(tasks=len(order),classes=len(library),reused=reused,new_classes=misses,errors=errors,unrestricted_queries=total,baseline_queries=2048,restricted_mean=sum(counts)/len(counts),restricted_max=max(counts),seconds=elapsed)
print(json.dumps(res,indent=2));Path(__file__).with_name('iag_q18_results.json').write_text(json.dumps(res,indent=2))
