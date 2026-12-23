import os,json,numpy as np
from pathlib import Path
d=Path('study14')
r=json.load(open(d/'results.json'));z=np.load(d/'results.npz');a=z['loss'];names=list(z['names'])
t=np.load('scores.npz')
assert np.array_equal(z['ids'][:6],t['ids'])
print('max old loss drift',np.max(abs(a[:2,:6]-t['loss'][[0,6]])))
print('calibration and test shared ids',len(set(z['ids'][:2].ravel())&set(z['ids'][6:].ravel())))
for j,k in [(2,'local4'),(3,'local48'),(4,'predict4')]:
 p={}
 for i in range(28):
  q=np.load(d/f'l{i}.npz')
  for prefix in ('A','V'):p[prefix+str(i)]=q[prefix+str(j)]
 np.savez(d/(k+'.npz'),**p)
for i,k in enumerate(names):
 if k in ['constant','GPTQ']:continue
 path='study13/multi.npz' if k=='multi' else str(d/(k+'.npz'))
 size=2322762752+(0 if k=='base' else os.stat(path).st_size)
 diff=(a[i,6:]-a[1,6:]).mean(1)
 print(k,'bits',size*8/7615616512,'new loss delta',diff,'wins',sum(diff<0),'vs GPTQ %',100*np.expm1((a[i,6:]-a[0,6:]).mean()))
 assert size*8<=7615616512*2.5
