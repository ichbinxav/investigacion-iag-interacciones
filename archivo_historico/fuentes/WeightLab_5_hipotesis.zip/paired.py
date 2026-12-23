import numpy as np
from collections import defaultdict
a=defaultdict(list)
for f in ['meas.txt','ab.txt']:
 for l in open(f):
  t,i,k,n,*z=l.split()
  if t!='dev':a[k]+=list(map(float,z[:-1]))
idx=np.random.default_rng(42).integers(48,size=(20000,48))
for k in a:
 if len(a[k])==48:
  d=np.subtract(a[k],a['haar'])
  print(k,np.exp(np.mean(a[k])),100*np.expm1(d.mean()),np.percentile(100*np.expm1(d[idx].mean(1)),[2.5,97.5]))
