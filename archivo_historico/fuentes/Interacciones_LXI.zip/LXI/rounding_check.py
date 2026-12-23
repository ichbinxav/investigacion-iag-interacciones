"""Small independent exhaustive check of minimax subset rounding, exact fractions."""
from itertools import product,combinations_with_replacement
from fractions import Fraction as F
def objective(p,b):
 e=[x-y for x,y in zip(p,b)]
 return max(sum(max(0,x) for x in e),sum(max(0,-x) for x in e))
for n in range(1,8):
 mx=F();cases=0
 for a in combinations_with_replacement(range(5),n):
    p=[F(i,5) for i in a[::-1]]
    s=sum(p);k=int(s);r=k+int(s-k>1-p[k])
    v=objective(p,[int(i<r) for i in range(n)])
    assert v==min(objective(p,b) for b in product((0,1),repeat=n))
    mx=max(mx,v);cases+=1
 print(n,cases,str(mx))
