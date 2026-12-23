import itertools,csv,math
from functools import lru_cache
# Exact cost-optimal acquisition of independent binary checks, heterogeneous prices and known Bernoulli probabilities.
def solve(p,c,k):
 n=len(p)
 @lru_cache(None)
 def dp(mask,s):
  if s>=k or s+mask.bit_count()<k:return (0.,-1)
  return min((c[i]+p[i]*dp(mask^(1<<i),s+1)[0]+(1-p[i])*dp(mask^(1<<i),s)[0],i) for i in range(n) if mask>>i&1)
 def cost(order):
  total=0
  for x in itertools.product((0,1),repeat=n):
   prob=math.prod(p[i] if x[i] else 1-p[i] for i in range(n)); s=0; v=0
   for t,i in enumerate(order):
    s+=x[i];v+=c[i]
    if s>=k or s+n-t-1<k:break
   total+=prob*v
  return total
 return [sum(c),cost(range(n)),cost(sorted(range(n),key=lambda i:c[i])),cost(sorted(range(n),key=lambda i:p[i]/c[i],reverse=True)),cost(sorted(range(n),key=lambda i:(1-p[i])/c[i],reverse=True)),dp((1<<n)-1,0)[0]]
if __name__=='__main__':
 import random,statistics
 rng=random.Random(741); rows=[]
 for scenario in ['equal','heterogeneous','rare_positive']:
  for j in range(100):
   p=[rng.uniform(.02,.2) if scenario=='rare_positive' else rng.uniform(.05,.95) for _ in range(8)];c=[1]*8 if scenario=='equal' else [rng.uniform(.5,8) for _ in range(8)]
   v=solve(p,c,5);assert v[-1]<=min(v[:-1])+1e-8;rows.append([scenario,j,*v])
 with open('synthetic.csv','w') as f:
  w=csv.writer(f);w.writerow(['scenario','id','full','fixed','cheap_first','positive_per_cost','negative_per_cost','optimal']);w.writerows(rows)
 for s in set(r[0] for r in rows):
  a=[r[2:] for r in rows if r[0]==s];v=[statistics.mean(x) for x in zip(*a)];print(s,v,'vs best fixed heuristic',1-v[-1]/min(v[1:-1]))
