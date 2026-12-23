from fractions import Fraction as F
def lines(k,L):
 yield F(0),F(k)
 for t in range(k):
    n=k-t
    for r in range(1,n+1):
        a=F(r*(n+1-r),(n+1)*(L-1))
        yield 40*a,F((n+1-r)*t,n+1)-2*a
def solve(k,L):
 c=list(lines(k,L))
 def R(x):return max(p+x*q for p,q in c)
 # The maximum of falling lines decreases, that of rising lines increases.
 x=min(max((p-a)/(b-q) for p,q in c if q<0) for a,b in c if b>=0)
 x=max(F(0),min(x,F(20)))
 return x,R(x),R(F(2))
for L in range(2,8):print(L,*solve(15,L))
for t in range(15):
 for r in range(1,16-t):
    assert (16-t-r)*(4*t+15*r)<=60*(16-t)
for L in range(2,8):
 assert solve(15,L)[1]==F(2400,15*(L-1)+8)
