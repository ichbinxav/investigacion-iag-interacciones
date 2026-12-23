from math import comb as C
from fractions import Fraction as F
def risk(m,s,K):
 out=F(0)
 for t in range(s+1):
  for w in range(K+1-s+t):
   vals=[]
   if not t+w:continue
   for b in range(int(t==0),w+1):
    r=s-t+w-b;h=t+b
    p=F(C(h,h//2),2**h)
    g=1+(20*b*(r+1))//(40-2*(r+1))
    l=min(m-r,8*p.denominator//(p.denominator-p.numerator));vals.append((2*g)**b*p**(m-l-r)/C(l,8))
   v=C(m,8)*C(s,t)*C(256-s,w)*min(vals)
   out+=v
 return out
if __name__=='__main__':
 for K in range(1,16):
    v,s=max((risk(78,s,K),s) for s in range(16))
    print(K,s,float(v))
