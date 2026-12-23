from certificate import Guard
from itertools import product
from fractions import Fraction as F
import pandas as pd
def boom():raise AssertionError()
nchecks=0
for n in range(2,9):
 for a in ['0.001','0.1','0.25','0.5']:
  for v in product([0.,1.,2.],repeat=n):
   bad=0
   for i in range(n):
    g=Guard(a);g.calibrate([(u,0,0) for j,u in enumerate(v) if j!=i])
    bad+=g.predict(v[i],lambda:0)[0]!=0
   assert F(bad,n)<=F(a);nchecks+=1
print('rank tests',nchecks)
g=Guard();assert g.calibrate([(1.,0,0)]*998)==float('inf')
assert g.calibrate([(1.,0,0)]*999)==1
assert g.predict(1,lambda:0)==(0,True) and g.predict(2,boom)==(1,False)
assert g.predict(float('nan'),lambda:0)==(0,True)
x=pd.read_csv('extend.csv');y=pd.read_csv('cases.csv')
for i,r in x[(x.model=='ridge')&(x.alpha==.001)].iterrows():
 p=y[y.split==r.split];assert len(p)==700
 assert (abs(p.predicted)<=r.threshold).equals(p.retry)
 assert ((p.full>0)==p.label).sum()==r.base
 assert p.lost.sum()==r.lost
 assert (p.retry.sum()==r.retry)
print('threshold and replay OK')
