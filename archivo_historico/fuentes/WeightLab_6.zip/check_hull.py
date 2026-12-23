from pathlib import Path
import numpy as np,itertools,sys
sys.path.insert(0,'py')
from hull import cuts
r=np.random.default_rng(625);g=4;m=3;t=5
allj=np.array(list(itertools.product(range(m),repeat=g)));n=0;worst=0
for i in range(80):
    p=r.dirichlet(np.ones(g),size=t).T
    e=r.normal(size=(g,m,t))
    if i%10==0:e[:]=0
    z=p[:,None]*np.exp(e);h=p[:,None]*e
    N=r.integers(1,150,(g,m))
    cap=int((N.min(1).sum()+N.max(1).sum())/2)
    js=allj[N[np.arange(g),allj].sum(1)<=cap]
    n+=len(js)
    a=cuts(z,h,N,cap,js[0],rounds=10)
    obj=(np.log(z[np.arange(g),js].sum(1))-h[np.arange(g),js].sum(1)).mean(1)
    worst=max(worst,a['lower']-obj.min())
    assert a['lower']<=obj.min()+1e-10
    assert abs(a['upper']-obj[0])<1e-10
print(n,'feasible assignments in 80 checks, worst excess',worst)
