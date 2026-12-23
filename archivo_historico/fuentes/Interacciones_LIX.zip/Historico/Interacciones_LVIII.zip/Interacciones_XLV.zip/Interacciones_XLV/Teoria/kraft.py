"""Kraft lower bound, integer counting and rational inequality."""
from fractions import Fraction as F
from collections import Counter
import math
def histogram(n,B):
 states=Counter({(0,0):1})
 for i in range(n):
    other=Counter()
    for (r,k),v in states.items():
      other[0,k+1]+=v  # append 1
      other[(r+1)%B,k+(r==0)]+=v # append 0
    states=other
 hist=Counter()
 for (r,k),v in states.items():hist[k]+=v
 assert sum(hist.values())==2**n
 return hist
def bound(n,B,scale=10**8):
 hist=histogram(n,B)
 def above(a):
    return sum(v*a**k*scale**(n-k) for k,v in hist.items())>scale**n
 lo=0;hi=scale+1
 while hi-lo>1:
    a=(lo+hi)//2
    if above(a):hi=a
    else:lo=a
 assert above(hi) and not above(lo)
 x=F(hi,scale)
 print(n,B,x,-math.log2(x), 'approx partition',sum(v*float(x)**k for k,v in hist.items()))
if __name__=='__main__':bound(128,16)

def integer_lower():
    # Distribution pi(x) = a^C / Z.  mu times the Kraft inequality.
    H=histogram(128,16)
    a=F(20669653,100000000)
    Z=sum(t*a**c for c,t in H.items())
    assert Z>1
    mu=F(143,100)
    L=-mu
    E=0
    for c,t in sorted(H.items()):
       p=a**c/Z
       E+=c*t*p
       # Difference of p*m + mu*2^(-m) between m+1 and m is p - mu*2^(-m-1).
       m=0
       while p < mu/(1<<(m+1)):m+=1
       assert p>=mu/(1<<(m+1)) and (m==0 or p<=mu/(1<<m))
       L+=t*(p*m+mu/(1<<m))
    lower=L/E
    upper=F(43,18)
    assert lower>F(22756,10000) and upper/F(22756,10000)<F(105,100)
    print('LB',float(lower),'UB',float(upper),'gap_percent',float(100*(upper/lower-1)),'simple gap_percent',float(100*(upper/F(22756,10000)-1)))
    print('exact',lower)
if __name__=='__main__':integer_lower()
