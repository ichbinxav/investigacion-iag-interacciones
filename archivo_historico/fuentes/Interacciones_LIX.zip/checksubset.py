from math import comb
from fractions import Fraction as Q
import subset
def alternative(m,s):
 total=Q()
 for common in range(s):
  lost=s-common
  for added in range(lost+1):
   costs=[]
   for free in range(added+1):
    r=common+free
    grids=added-free
    cells=1
    while (2+Q(20*grids,cells))*(1+r)>=40:cells+=1
    h=lost+grids
    p=Q(comb(h,h//2),2**h)
    costs.append((2*cells)**grids*min(p**(j-r) * Q(comb(m,j),comb(m-8,j)) for j in range(r,m-7))/comb(m,8))
   total+=min(costs)*comb(s,common)*comb(256-s,added)
 return total*comb(m,m-8)
for m in [77,78,79,80]:
 for s in range(16):
    z=alternative(m,s);assert z==subset.risk(m,s)
    print(m,s,float(z),z< Q(1,1000))
    if m>=78:assert z<Q(1,1000)
