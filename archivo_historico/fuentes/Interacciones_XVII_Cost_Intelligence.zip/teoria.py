"""Finite exact optimizer for first success with independent Bernoulli outcomes."""
import numpy as np,itertools
from functools import lru_cache
def expected(order,p,c):
 q=1;v=0
 for i in order:v+=q*c[i];q*=1-p[i]
 return v
def optimum(p,run,req,prices):
 n=len(p);full=(1<<n)-1
 @lru_cache(None)
 def stock(mask):
  if not mask:return 0
  b=mask&-mask;i=b.bit_length()-1
  return stock(mask^b)|req[i]
 def cost(i,mask):
  new=req[i]&~stock(mask)
  return run[i]+sum(prices[j] for j in range(len(prices)) if new>>j&1)
 @lru_cache(None)
 def dp(mask):
  if mask==full:return 0.,-1
  return min((cost(i,mask)+(1-p[i])*dp(mask|1<<i)[0],i) for i in range(n) if not mask>>i&1)
 def greedy(mask):
  return max((i for i in range(n) if not mask>>i&1),key=lambda i:p[i]/cost(i,mask))
 def order(policy):
  mask=0;v=0;q=1;seq=[]
  while mask!=full:
   i=policy(mask);v+=q*cost(i,mask);q*=1-p[i];mask|=1<<i;seq.append(i)
  return v,seq
 o,seq=order(lambda m:dp(m)[1]);g,gs=order(greedy);assert np.isclose(o,dp(0)[0])
 return o,g,seq,gs
rng=np.random.default_rng(17)
for n in range(2,8):
 for _ in range(10):
  p=rng.uniform(.01,.99,n);c=rng.uniform(1,100,n)
  order=np.argsort(-p/c)
  brute=min(expected(o,p,c) for o in itertools.permutations(range(n)))
  assert np.isclose(brute,expected(order,p,c))
print('60 exhaustive permutation checks, cost ratio theorem OK')
rat=[];example=None
for i in range(100):
 p=rng.uniform(.05,.7,10);run=rng.uniform(10,30,10);req=[1<<int(i) | 1<<int(j) for i,j in rng.integers(0,5,(10,2))];prices=rng.uniform(20,300,5)
 o,g,s,t=optimum(p,run,req,prices);assert o<=g+1e-8
 rat.append(1-o/g)
 if example is None or rat[-1]>example[0]:example=(rat[-1],p.tolist(),run.tolist(),req,prices.tolist(),o,g,s,t)
print('100 synthetic inventory instances, median, mean and max expected gain vs greedy:',np.median(rat),np.mean(rat),max(rat))
print('Largest example',example)
