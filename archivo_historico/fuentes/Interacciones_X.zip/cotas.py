"""Learn affine upper bounds with a single column or product. Only empirical."""
from datos import datasets
import numpy as np,csv,itertools
def best(A,names,y,a):
 # choose tightest mean upper line fitted in the first 20%, widened on the next 20%
 best=None
 for i,j in itertools.chain(((k,-1) for k in range(A.shape[1])),itertools.combinations(range(A.shape[1]),2)):
  if j>=0 and A.shape[1]>15 and (i>=10 or j>=10):continue
  x=A[:2*a,i].astype(float)
  if j>=0:x*=A[:2*a,j]
  v=x[:a];vv=v-v.mean();den=(vv*vv).sum()
  if not den:continue
  s=float((vv*y[:a]).sum()/den);b=float((y[:2*a]-s*x).max())
  size=float((x[a:]*s+b).mean())
  if best is None or size<best[0]:best=size,i,j,s,b
 size,i,j,s,b=best
 out=A[2*a:,i].astype(float)
 if j>=0:out*=A[2*a:,j]
 return names[i]+(' * '+names[j] if j>=0 else ''),s,b,s*out+b
with open('cotas.csv','w') as f:
 w=csv.writer(f);w.writerow('data formula slope offset bound_violations max_violation threshold test positives queries missed'.split())
 for label,A,names,y,thresholds in datasets():
  a=len(y)//5
  name,s,b,upper=best(A,names,y,a)
  t=y[2*a:]
  for H in thresholds:
   r=[label,name,s,b,int((t>upper+1e-8).sum()),float((t-upper).max()),H,len(t),int((t>=H).sum()),int((upper+1e-8>=H).sum()),int(((t>=H)&(upper+1e-8<H)).sum())]
   print(r,flush=True);w.writerow(r);f.flush()

