from math import comb as C
from fractions import Fraction as F
def risk(m,s,detail=False):
 out=F(0)
 for t in range(s+1):
  for w in range(16-s+t):
   vals=[]
   if not t+w:continue
   for b in range(int(t==0),w+1):
    r=s-t+w-b;h=t+b
    p=F(C(h,h//2),2**h)
    g=1+(20*b*(r+1))//(40-2*(r+1))
    vals.append((2*g)**b*p**(m-8-r))
   v=C(m,8)*C(s,t)*C(256-s,w)*min(vals)
   if detail and v>1e-6:print(t,w,vals.index(min(vals)),float(v))
   out+=v
 return out
if __name__=='__main__':
 for m in range(80,87):
    v,s=max((risk(m,s),s) for s in range(16));print(m,float(v),s)
 risk(80,15,True)
