"""Overlapping exception quotas. Exhaustive comparison to all certificates."""
from itertools import product
import csv
def all_tests(lengths,ks):
 n=sum(lengths);m=len(lengths)
 starts=[sum(lengths[:i]) for i in range(m)]
 full=[((1<<l)-1)<<s for s,l in zip(starts,lengths)]
 groups=[[i for i in range(m) if g>>i&1] for g in range(1,1<<m)]
 H={};T={};totals={}
 for y in range(1<<n):
  h=[];t=[]
  for s,l,k in zip(starts,lengths,ks):
   a=0;c=mask=0
   for j in range(s,s+l):
    if (y>>j)&1:c+=a>k
    else:
     if a<=k:mask|=1<<j
     a+=1
   t.append(mask);h.append(c)
  H[y]=h;T[y]=t;totals[y]=[sum(h[i] for i in g) for g in groups]
 supers={y:[z for z in H if z!=y and y&z==y] for y in H}
 count=cases=0
 for cap in product([0,1,n+1],repeat=len(groups)):
  count+=1
  valid={y for y in H if all(a<=b for a,b in zip(totals[y],cap))}
  for y in valid:
   cases+=1
   covered={i for g,a,b in zip(groups,totals[y],cap) if a==b for i in g}
   must=y
   for i in range(m):must|=T[y][i] if i in covered else full[i]
   diffs=[z^y for z in supers[y] if z in valid]
   # All supersets of the claimed certificate, and only those, must certify.
   rem=((1<<n)-1)^y;sub=rem
   while True:
    seen=sub|y
    assert (seen&must==must)==all(seen&d for d in diffs)
    if sub==0:break
    sub=(sub-1)&rem
 return [str(lengths),str(ks),count,cases]
if __name__=='__main__':
 with open('verificacion_red.csv','w') as f:
  w=csv.writer(f);w.writerow(['n','k','redes','casos'])
  for ks in [(0,0,0),(0,1,0),(1,0,1)]:
   r=all_tests((3,2,2),ks);w.writerow(r);print(r,flush=True)
