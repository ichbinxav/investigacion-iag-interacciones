import numpy as np,itertools
from core import choose
w=np.load('weights.npy')
assert w.sum()==984 and min(w)==0
cells=np.split(w,np.cumsum([16]*8+[4]*4)[:-1])
s=[abs(a-b) for g in cells for a,b in itertools.combinations(g,2)]
assert len(s)==984 and min(s)==1
print('pairs',len(s),'min response to 512',min(s)*512/984)
candidates=[(np.array([1.,0.]),1),(np.array([0.,1.]),.5)]
C=np.diag([4.,2.])
def gain(x):return np.sum((C@x)**2),x@C@x
for noise,cost,minimum,expected in [([0,0],[1,1],0,0),([4,0],[1,1],0,1),([0,0],[4,1],0,1),([0,0],[4,1],1,None)]:
 r=choose(candidates,gain,noise,cost,minimum,1);print(r);assert r[1]==expected
