"""Small brute force problems with bona fide categorical distributions."""
from prune7 import run
from tangent7 import restrict
from dominance import robust
from tree7 import tree
from itertools import product
import numpy as np,json
rng=np.random.default_rng(71481);n=ne=0;worst=0.;worst2=0.
for i in range(60):
 g,k,t=4,3,7;J=np.arange(g)
 p=rng.dirichlet(np.ones(g),size=t).T
 e=rng.normal(size=(g,k,t))
 if i%10==0:e[:]=0
 z=p[:,None]*np.exp(e);h=p[:,None]*e
 costs=rng.integers(10,100,(g,k));cap=int((costs.min(1).sum()+costs.max(1).sum())/2)
 opts=np.array(list(product(range(k),repeat=g)))
 scores=(np.log(z[J,opts].sum(1))-h[J,opts].sum(1)).mean(1)
 ok=costs[J,opts].sum(1)<=cap
 n+=len(opts);ne+=int(ok.sum())
 start=opts[ok][0]
 r=run(z,h,costs,cap,start,rounds=5)
 assert scores[ok].min()>=r['lower']-1.e-9
 assert abs(scores[ok][0]-r['upper'])<1.e-9
 for result in (restrict(z,h,start),robust(z,h,start)):
    rem=result['remaining'];valid=np.array([all(c[j] in rem[j] for j in J) for c in opts])
    assert abs(scores[valid].min()-scores.min())<1.e-9
    worst=max(worst,scores[valid].min()-scores.min())
 for limit in [3,500]:
    s=tree(z,h,start,limit)
    assert s['lower']-1.e-9<=scores.min()<=s['upper']+1.e-9
    if limit==500:assert abs(s['upper']-scores.min())<1.e-9
    worst2=max(worst2,s['lower']-scores.min(),r['lower']-scores[ok].min())
# randomized identity for tied vs two degrees of freedom
e=0
for i in range(1000):
 X=rng.normal(size=(64,2));y=rng.normal(size=64)
 if i%10==0:X[:,1]=X[:,0]
 X-=X.mean(0);y-=y.mean()
 H=X.T@X/len(X);H+=.25*np.diag(H.diagonal())+1.e-10*np.eye(2)
 b=y@X/len(X);v=np.linalg.solve(H,b)
 gain=b@v-b.sum()**2/H.sum()
 err=abs(gain-np.linalg.det(H)*np.diff(v)[0]**2/H.sum());e=max(e,float(err))
assert e<1.e-10
print(dict(cases=60,assignments=n,feasible=ne,worst_removed=worst,worst_lower_excess=worst2,identity_error=e))
