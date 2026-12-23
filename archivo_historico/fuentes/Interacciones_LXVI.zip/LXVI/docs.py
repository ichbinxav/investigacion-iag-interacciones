import pandas as pd,numpy as np
from certificate import Guard
x=pd.read_csv('../LXV/routes.csv').merge(pd.read_csv('../LXV/hybrid.csv'),on=['domain','i'],how='left')
h=x.p_hot>=.5
small=np.where(h,x.hybrid,x.wiki);hit=np.where(h,x.hit,x.wiki_ok);full=x.full.values
assert len(x)==3205 and small.sum()==1778749 and hit.sum()==3189
rng=np.random.default_rng(6605);rows=[]
for r in range(30):
 j=rng.permutation(len(x));c=j[:1000];t=j[1000:]
 for method,s in [('domain',np.maximum(x.p_hot,1-x.p_hot).values),('relative',1-small/full),('fixed',np.ones(len(x)))]:
  for a in [.001,.005,.01]:
   cut=Guard(a).calibrate([(s[i],0,int(hit[i])) for i in c])
   keep=s[t]>cut;miss=int(sum(keep&(hit[t]==0)));cost=np.where(keep,small[t],full[t]).sum()
   rows.append([r,method,a,keep.sum(),miss,1-cost/full[t].sum()])
d=pd.DataFrame(rows,columns='split policy alpha compressed missing saving'.split());d.to_csv('docs.csv',index=False)
print(d.groupby(['policy','alpha']).agg({'compressed':'mean','missing':['mean','max'],'saving':['mean','min','max']}).to_string())
