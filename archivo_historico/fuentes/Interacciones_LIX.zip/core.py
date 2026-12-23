"""Exploratory policy selection. Units are supplied by the caller."""
from dataclasses import dataclass
from legacy import verify,old
import sense
from retry78 import solve80 as find78
from retry import solve80 as find80
@dataclass
class Plan:
 name:str
 m:int
 ms:float
 risk:float
 abstain:float
 memory:float=0
 joules:float=0
 verified:bool=True
def choose(plans,measurement,cpu,fallback,risk=.001,energy=0,ram=float('inf'),max_mean_ms=float('inf'),strict=True):
 viable=[(measurement*p.m+cpu*p.ms+energy*p.joules+p.abstain*fallback,p.name) for p in plans
 if p.risk<=risk and (p.verified or not strict) and p.memory<=ram and p.ms<=max_mean_ms]
 return min(viable) if viable else None
def acquire(m,read,rng):
 A=rng.integers(2,size=(m,256)).astype(float)
 return A,read(A)
def infer(A,y):
 m=len(y)
 if m in [78,80]:
    z=(find78 if m==78 else find80)(A,y)
    return ('candidate_only',z) if z is not None else ('abstain',None)
 if m>=100:
    _,s=(old.verify111 if m==111 else verify)(A,y)
    return ('grid_witness',s) if s is not None else ('abstain',None)
 raise ValueError('unsupported design')
if __name__=='__main__':
 import numpy as np,pandas as pd
 d=pd.read_csv('history.csv')
 plans=[Plan('grid'+str(m),m,g.ms.mean(),(old.bound if m==111 else sense.bound)(m)[0],g.abstain.mean()) for m,g in d.groupby('m')]
 for name,m in [('retry',80),('retry78',78)]:
    a=pd.read_csv(name+'.csv')
    plans.append(Plan(name,m,a.ms.mean(),1,1-a.feasible.mean(),verified=False))
 for p in plans:
    print(p)
    A,y=acquire(p.m,lambda A:A[:,0]*100,np.random.default_rng(59))
    status,z=infer(A,y);print(status)
    assert (z=={0} if p.verified else set(np.flatnonzero(z))=={0})
 for price in [0,.1,.4,1,10]:
    print(price,choose(plans,price,1,256*price))
