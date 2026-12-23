from itertools import product
from math import ceil
count=0
for n in range(1,9):
 for B in range(1,n+1):
  for e in range(3):
   L=ceil(n*(e+1)/B)
   a=[[]for _ in range(L)]
   for t in range(n*(e+1)):a[t%L].append(t//(e+1))
   assert all(len(q)==len(set(q))<=B for q in a)
   for z in range(1<<n):
    # Every alternative differs in signed target by one per mismatched included bit.
    for y in range(1<<n):
     if z==y:continue
     err=sum(any((z^y)>>i&1 for i in q) for q in a)
     assert err>e
     count+=1
print(count)
