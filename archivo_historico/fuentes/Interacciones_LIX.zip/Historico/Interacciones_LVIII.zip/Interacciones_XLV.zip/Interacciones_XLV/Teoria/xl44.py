from fractions import Fraction as F
import json
from prefix_check import check
from tile import bound
from kraft import integer_lower
integer_lower()
for k,D in [(2,16),(6,21)]:
 def q(d):return json.load(open(f'proofs/n{k}b{k}d{d}.json'))['q']
 assert q(3)==q(D)
a=3*(bound(128,3)[0]-1)
b=check(3)[0]
assert a==F(2055,5301) and b==F(9,8)
for d in range(2,18):
 l,u=(bound(128,2)[0],check(2)[1]) if d==2 else (1+a/d,1+b/d)
 print(d-1,l,u,float(100*(u/l-1)),u/l<F(21,20))
