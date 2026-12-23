"""Experimental, no connection to physical systems."""
from dataclasses import dataclass,asdict
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Interacciones_LIII_Core'))
from control import alarm
@dataclass(frozen=True)
class Costs:
    acquisition:float=0
    calibration:float=0
    compute:float=0
    retries:float=0
    verification:float=0
    false_alarm:float=0
    misses:float=0
    degradation:float=0
    energy:float=0
    hardware:float=0
    integration:float=0
    maintenance:float=0
    labor:float=0
    latency:float=0
    def total(self):
        a=list(asdict(self).values())
        if not all(math.isfinite(x) and x>=0 for x in a):raise ValueError()
        return sum(a)
def plan(n,groups,eps=0,threshold=.9,ceiling=math.inf):
    """groups maps hardware maximum width to (cost per call, estimated probability of positive block)."""
    if n<=0 or eps<0:raise ValueError()
    routes=[]
    for b,(c,p) in groups.items():
        if b<=0 or not 0<=p<=1 or not c>=0:raise ValueError()
        k=(n+b-1)//b
        pred=c*((1-(1-p)**k)/p if p else k)
        if k*c<=ceiling:routes.append(dict(b=b,expected=pred,limit=k,lower_negative=k,eps=eps,threshold=threshold,worst_cost=c*k))
    return sorted(routes,key=lambda a:a['expected'])
def decide(n,routes,reader):
    if not routes:return {'status':'abstain'}
    v=routes[0];hit,count=alarm(n,reader,v['b'],v['threshold'],v['eps'])
    return {'status':('abstain' if hit is None else 'alarm' if hit else 'clear'),'count':count,'conditional_error_bound':None if hit is None else 0}
def dp(p,c):
    """Minimum expected OR evaluation for independent disjoint tests."""
    vals=[0.]
    for state in range(1,1<<len(p)):
        vals.append(min(c[i]+(1-p[i])*vals[state^(1<<i)] for i in range(len(p)) if state>>i&1))
    return vals[-1]
if __name__=='__main__':
    import numpy as np
    x=np.zeros(256);x[125]=1
    route=plan(len(x),{16:(1,.2),64:(1.5,.4)})
    print(route,decide(len(x),route,lambda i,j:x[i:j].max()))
    assert decide(1,plan(1,{1:(1,.5)},.1),lambda i,j:.89)['status']=='abstain'
    assert decide(256,route,lambda i,j:x[i:j].max())['status']=='alarm'
    assert Costs(1,2).total()==3
    rng=np.random.default_rng(53)
    for n in range(2,13):
        p=rng.random(n);c=1+rng.random(n);v=0
        for i in np.argsort(p/c):v=c[i]+(1-p[i])*v
        assert abs(v-dp(p,c))<1e-10
    print('DP versus greedy, 11/11 OK')
