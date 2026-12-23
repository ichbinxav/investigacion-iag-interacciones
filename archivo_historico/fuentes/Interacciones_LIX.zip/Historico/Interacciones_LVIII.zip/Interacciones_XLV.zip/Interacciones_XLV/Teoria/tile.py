"""Bounds for B >= 6 by independent tiles. Integer budgets via rational arithmetic."""
from fractions import Fraction as F
import json
def cert(x,k):
 return x.bit_count()+sum(not(x>>i&1) and (i==0 or x>>(i-1)&1) for i in range(k))
def tile(k,d):
 o=json.load(open(f'proofs/n{k}b{k}d{d}.json'))
 Z=sum(F(p)/cert(x,k) for x,p in enumerate(o['q']))
 return (F(o['lower'])-1)/Z,1/Z
def bound(n,d):
 data={k:tile(k,d) for k in range(2,7)}
 # maximize numerator - r denominator for the excess ratio with separators
 r=F(0)
 for _ in range(100):
    M=[(F(0),F(0),F(0),[])]
    for i in range(1,n+2):
        def step(k):
            a,b=data[k] if k else (0,0)
            _,p,q,h=M[i-k-1]
            return (a+p-r*(b+q+1),a+p,b+q+1,h+[k])
        M.append(max(step(k) for k in [0,*data] if k<i))
    _,p,q,h=M[-1];new=p/(q-1)
    if new==r:return 1+r,[h.count(i) for i in range(2,7)],len(h)-1
    r=new
 raise RuntimeError()
if __name__=='__main__':
 for d in range(1,5):
    R,h,g=bound(128,d);print(d-1,R,float(R),h,g)
