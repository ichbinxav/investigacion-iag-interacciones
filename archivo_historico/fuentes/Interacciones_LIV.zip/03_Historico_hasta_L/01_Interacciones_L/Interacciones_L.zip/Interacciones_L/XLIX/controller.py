"""Experimental fixed-mask and randomized plans. Only for sums calibrated as specified."""
from core import catalog,Instrument,plan
from risk import Sensor,plan as fresh,check
import numpy as np
def configure(s,k,f,step=None,minimum=None,delta=None,drift=0,cap=256):
    assert f>=0 and 1<=cap<=256 and drift>=0 and s.cost>=0 and s.ms>=0 and s.analog>=0 and s.quantum>=0
    eps=s.eps();allowed=[]
    if k is not None:
        for name,(A,d,K,F) in catalog().items():
            if not (1<=k<=K and f<=F and d+1<=s.levels and len(A)<=cap and A.sum(1).max()<=s.capacity*d):continue
            if (eps==0 and not drift) or (step and step>d*(2*eps+drift)):
                allowed.append(dict(name=name,m=len(A),cost=s.cost*len(A),ms=s.ms*len(A),risk=0))
    if minimum and delta:
        a=fresh(s,minimum,f,delta,cap=cap)
        if a:
            c,t,m,L,p=a;allowed.append(dict(name='fresh',m=m,cost=c,ms=t,risk=p,L=L))
    return sorted(allowed,key=lambda x:(x['risk'],x['cost'],x['m'])) or ['abstain']
if __name__=='__main__':
 s=Sensor()
 assert configure(s,15,4,step=16,drift=.5,cap=64)[0]['m']==56
 assert configure(s,15,4,step=16,drift=1,cap=64)==['abstain']
 assert configure(s,None,4,minimum=32,delta=1e-6)[0]['m']==21
 assert configure(s,None,4)==['abstain']
 assert check(np.zeros(32),s,4,7,32,1e-6,False)=='abstain'
 print(configure(s,15,4,step=16,minimum=32,delta=1e-6))
