import itertools,numpy as np
from core import *
from cap import risk
from fractions import Fraction as F
def check_bounds():
 cases=0
 for n in itertools.product(range(1,4),repeat=3):
    domain=list(itertools.product(*(range(v+1) for v in n)))
    for m in range(4):
        for a in set(u[:m] for u in domain):
            for f in range(3):
                fit=[sum(x) for x in domain if sum(z!=v for z,v in zip(a,x))<=f]
                assert (min(fit),max(fit))==partition_bounds(n,dict(enumerate(a)),{},f)
                cases+=1
 return cases
print('intervals',check_bounds())
print(choose([Policy('skip',0,0,0,0,None),Policy('sql',1,0,.001,0,0)],0,2,1))
assert max(risk(56,s,1)+risk(78,s,9) for s in range(16))<F(94,1000000)
A=np.random.default_rng(60).integers(2,size=(100,256)).astype(float)
assert sensing(A,A[:,0]*100)==(56,{0})
print('OK')
