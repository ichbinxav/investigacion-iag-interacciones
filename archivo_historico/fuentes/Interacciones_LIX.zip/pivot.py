from math import comb as C
from fractions import Fraction as F
def risk(m,s):
 return C(m,8)*sum(C(s,t)*C(256-s,w)*F(C(t,t//2),2**t)**(m-8-(s-t+w)) for t in range(1,s+1) for w in range(t+1))
for m in range(80,96):
 a=max(risk(m,s) for s in range(1,16));print(m,float(a))
