# Finite-horizon Bayes laboratory. Discrete prior, noisy binary masks.
import numpy as np,csv,itertools
from functools import lru_cache
def solve(seed):
 rng=np.random.default_rng(seed)
 truth=np.array(list(itertools.product([0,1],repeat=5)))
 q=rng.uniform(.01,.25,5)
 p=np.prod(np.where(truth,q,1-q),axis=1)
 mask=np.r_[np.eye(5),rng.integers(0,2,(4,5))]
 cost=rng.integers(1,4,9)
 noise=rng.uniform(.01,.12,9)
 likelihood=(truth@mask.T>0)*(1-2*noise)+noise
 @lru_cache(None)
 def state(obs):
    w=p.copy();b=6
    for i,r in obs:
        w*=likelihood[:,i] if r else 1-likelihood[:,i];b-=cost[i]
    w/=w.sum();m=w@truth;loss=np.minimum(4*m,1-m).sum()
    return w,b,loss
 @lru_cache(None)
 def policy(obs,greedy):
    w,b,loss=state(obs);best=(loss,-1);children={}
    for i in range(len(cost)):
        if cost[i]>b or i in dict(obs):continue
        prob=w@likelihood[:,i];nxt=[tuple(sorted(obs+((i,v),))) for v in [0,1]]
        children[i]=(nxt,prob)
        risk=.02*cost[i]+sum(pi*(state(s)[2] if greedy else policy(s,False)[0]) for s,pi in zip(nxt,[1-prob,prob]))
        best=min(best,(risk,i))
    if greedy and best[1]>=0:
        i=best[1];nxt,prob=children[i]
        return .02*cost[i]+sum(pi*policy(s,True)[0] for s,pi in zip(nxt,[1-prob,prob])),i
    return best
 a=policy((),False);g=policy((),True);assert a[0]<=g[0]+1e-10
 return seed,*a,*g,state.cache_info().currsize
with open('sequence.csv','w') as f:
 w=csv.writer(f);w.writerow(['seed','opt','first','greedy','first_g','states'])
 for i in range(60):w.writerow(solve(i))
