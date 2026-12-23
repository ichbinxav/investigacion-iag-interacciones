import pandas as pd,numpy as np
from pathlib import Path
src=Path('xxxi');a=pd.concat([pd.read_csv(src/(x+'.csv')) for x in ('bench','extra','dynamic')],ignore_index=True)
methods=[1,2,5,6,7,8,9,10,14,*range(15,25),*range(28,40)]
a=a[a.method.isin(methods)].sort_values(['base','b','method'])
m=a.calls.to_numpy().reshape(-1,len(methods));g=a.drop_duplicates(['base','b'])[['base','b','pos']].reset_index(drop=True)
idx=[g.index[g.base==s].to_numpy() for s in g.base.unique()]
seq=[]
for start in range(0,max(map(len,idx)),32):
 for ids in idx:seq.extend(ids[start:start+32])
assert len(seq)==6413 and len(set(seq))==6413
def test(context,decay):
 s=np.zeros((13,len(methods)));c=np.zeros(13);global_s=np.zeros(len(methods));global_c=0;total=0
 for i in seq:
  t=min(g.pos[i],128-g.pos[i]);k=(min(8,t) if t<=8 else min(12,9+(t-9)//16)) if context else 0
  avg=global_s/max(1e-10,global_c)
  score=(s[k]+.5*avg)/(c[k]+.5)
  j=min(range(len(methods)),key=lambda j:(score[j],methods[j]!=18,j))
  total+=m[i,j]
  global_s=decay*global_s+m[i];global_c=decay*global_c+1
  s*=decay;c*=decay;s[k]+=m[i];c[k]+=1
 return int(total)
for cx in (False,True):
 for d in (1,.99,.95,.8):print(cx,d,test(cx,d))
print('best fixed',m.sum(axis=0).min(),'oracle',m.min(axis=1).sum())
