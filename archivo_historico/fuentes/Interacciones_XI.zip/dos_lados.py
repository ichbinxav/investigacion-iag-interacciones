"""Adaptive rule for one given order and fixed positive uncertainty radius."""
import numpy as np
from itertools import product,combinations_with_replacement
from leyes import limits
BIG=10**17
def probe(x,R,get):
 # sorted scores x, left index L is known negative, right U known positive, with sentinels.
 n=len(x);L=-1;U=n;q=-BIG;p=BIG;seen={}
 def read(i):
  nonlocal q,p
  if i not in seen:
   seen[i]=int(get(i))
   if seen[i]:p=min(p,int(x[i]))
   else:q=max(q,int(x[i]))
  return seen[i]
 while U-L>1:
  mid=(L+U)//2
  if read(mid):U=mid
  else:L=mid
 binary=len(seen)
 first_q,first_p=q,p
 i=L-1;j=U+1
 while True:
  advanced=False
  if i>=0 and x[i]>q-2*R:read(i);i-=1;advanced=True
  if j<n and x[j]<p+2*R:read(j);j+=1;advanced=True
  if not advanced:break
 assert q-p<2*R
 v=(x>=p+2*R).astype('i1')
 for i,y in seen.items():v[i]=y
 return v,len(seen),binary,int(((x>first_q-2*R)&(x<first_p+2*R)).sum())
def check(z,y,R):
 q,p=limits(z,y)
 if q-p>=2*R:return None
 M=int(((z>q-2*R)&(z<p+2*R)).sum())
 v,c,b,f=probe(z,R,lambda j:y[j])
 assert np.array_equal(v,y) and b<=len(y).bit_length() and M<=c<=b+2*M
 return M,c,b,f
if __name__=='__main__':
 num=0
 for n in range(1,8):
  Y=[np.array(bits) for bits in product([0,1],repeat=n)]
  for z in combinations_with_replacement(range(5),n):
   x=np.array(z)
   for R in [1,2]:
    for y in Y:
     if check(x,y,R):num+=1
 print('sorted lists with compatible labels',num,flush=True)
 from datos import data
 for tag in ['Jena','Chicago','Energia']:
  a,y,r,ts=data(tag)
  if tag=='Chicago':z=(a.end_time-a.start_time).to_numpy().astype('i8');R=2
  if tag=='Jena':z=np.rint(a.iloc[:,3].to_numpy()*100).astype('i8')*np.rint(a.iloc[:,4].to_numpy()*100).astype('i8');R=16378
  if tag=='Energia':z=np.rint(a.Voltage.to_numpy()*1000).astype('i8')*np.rint(a.Global_intensity.to_numpy()*1000).astype('i8');R=254635000
  ix=np.argsort(z,kind='stable')
  for t in ts:print(tag,t,check(z[ix],(y[ix]>=t).astype('i1'),R),flush=True)

