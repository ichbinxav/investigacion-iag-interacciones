import numpy as np
from pathlib import Path
rng=np.random.default_rng(625)
idx=rng.integers(63,size=(20000,63))
def load(f):return np.load(f)[:8064,:2].T
def comp(h,targets):
 d=h[0].reshape(63,128).mean(1)
 print('ppl,acc',np.exp(d.mean()),h[1].mean())
 for k,y in targets.items():
  g=d-y[0].reshape(63,128).mean(1)
  print('vs',k,100*np.expm1(g.mean()),np.percentile(100*np.expm1(g[idx].mean(1)),[2.5,97.5]))
safe=load('safe_hold.npy')
print('reference',np.exp(safe[0].mean()),safe[1].mean())
for path,src in (('','v4c'),('improved/','c124')):
 if not Path(path+'holdmetrics.npy').exists():continue
 joint,head,zero=np.load(path+'holdmetrics.npy').transpose(1,0,2)
 base=load(path+src+'_hold.npy')
 print(src)
 for n,h in zip(('base','zero','head','joint'),(base,zero,head,joint)):
  print(n);comp(h,{'safe':safe} if n!='joint' else {'safe':safe,'base':base,'head':head,'zero':zero})
if Path('g4scores.npy').exists():
 g=np.load('g4scores.npy');print('GPTQ local',np.exp(g.mean()))
 for path in ['','improved/']:
  d=np.load(path+'holdmetrics.npy')[0,0].reshape(63,128).mean(1)-g
  print(path,'vs g4',100*np.expm1(d.mean()),np.percentile(100*np.expm1(d[idx].mean(1)),[2.5,97.5]))
if Path('improved/negative_hold.npy').exists():
 h=load('improved/negative_hold.npy')
 print('exploratory negative')
 comp(h,{'safe':safe,'base':load('improved/c124_hold.npy')})
 print('vs GPTQ',100*np.expm1(h[0].mean()-np.load('g4scores.npy').mean()))
