from pathlib import Path
src=Path('kv.py').read_text()
for i in [4,8,12]:
 exec(src.replace('[:4]',f'[{i}:{i+4}]').replace('kv.csv',f'kv{i}.csv').replace('kv.json',f'kv{i}.json'),{})
import numpy as np
a=np.concatenate([np.loadtxt(f'kv{i}.csv',delimiter=',') for i in [4,8,12]])
for f in np.unique(a[:,3]):
 v=a[a[:,3]==f];r=a[a[:,3]==-1]
 print(f,v[:,4:].mean(0),np.median(v[:,5]),(v[:,5]<r[:,5]).sum(),[(l,v[v[:,0]==l,5].mean()) for l in [0,2,5]])
