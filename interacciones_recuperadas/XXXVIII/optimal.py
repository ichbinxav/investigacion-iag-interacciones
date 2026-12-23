from core import *
from itertools import product
from functools import lru_cache
cases=0
for n in range(1,7):
 for x in product((0,1),repeat=n):
    qs=[(i,j,int(any(x[i:j]))) for i in range(n) for j in range(i+1,n+1)]
    # Exhaustive alternative vectors, followed by multicover DP
    alts=[a for a in product((0,1),repeat=n) if a!=x]
    masks=[sum(1<<k for k,a in enumerate(alts) if int(any(a[i:j]))!=z) for i,j,z in qs]
    @lru_cache(None)
    def opt(left):
        if not left:return 0
        bit=left&-left
        return 1+min(opt(left&~m) for m in masks if m&bit)
    for start in range(3):
        log=qs[start::3]+[(i,i+1,x[i]) for i in range(n)]
        left=sum(1<<k for k in range(len(alts)) if sum((masks[qs.index(q)]>>k)&1 for q in log)<2)
        assert len(list(complete(list(x),log,1)))==opt(left)
        cases+=1
print(cases)
