from fractions import Fraction as F
import json
for d in [2,3,21]:
 o=json.load(open(f'surcharge{d}.json'))
 q=list(map(F,o['q']))
 def c(x):return x.bit_count()+sum(not(x>>i&1) and (not i or (x>>(i-1)&1)) for i in range(6))
 Z=sum(t/(c(x)+1) for x,t in enumerate(q))
 a=(F(o['lower'])-1)*d
 r=(18*a/Z+F(1,2))/(18/Z+F(3,2))
 print(d,a,Z,r,float(r))
 if d==21:
    for f in range(2,15):print(f,float(100*(F(9,8)-r)/(f+1+r)))
