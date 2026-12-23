import numpy as np,json,sys
from pathlib import Path
seq=np.load(Path(sys.argv[1])/'fair20.npz')['seq']
assert seq.shape==(41,25)
def grams(a):return {tuple(w[i:i+8]) for w in a for i in range(len(w)-7)}
seen=grams(seq[:20]);keep=[]
for j,w in enumerate(seq[20:]):
 g=grams([w])
 if not seen&g:keep.append(j)
 seen.update(g)
print('Retained windows without shared octets',keep)
for stage,path,pre in [('first','losses.npz','0'),('scaled','losses.npz','1'),('replica','replica.npz','1'),('compact','compact.npz','2')]:
 z=np.load(path);x=z[pre+'_independent'];y=z[pre+'_joint0.5']
 for ids in [np.arange(21),np.asarray(keep)]:
  a=x[ids];b=y[ids];idx=np.random.default_rng(23).integers(len(ids),size=(10000,len(ids)))
  print(stage,len(a),'baseline',a.mean(),'joint',b.mean(),'reduction',1-b.sum()/a.sum(),'CI',np.quantile(1-b[idx].sum(1)/a[idx].sum(1),[.025,.975]),'wins',(b<a).sum())
for r in json.load(open('replica.json')):print(r['method'],r['bytes'],r['bpw'],r['test'])
