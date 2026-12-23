"""Cross-fitted calibration of rescue settings, with reused historical evaluation cohort."""
import numpy as np,pandas as pd
from sklearn.model_selection import StratifiedKFold
d=pd.read_csv('rescue_plans.csv.gz',usecols=['id','base','rescue','type','cap','cost','hit'])
x=pd.read_csv('oracle.csv').query("method=='B'").set_index('id')
ids=sorted(d.id.unique());keys=['base','rescue','type','cap']
cost=d.pivot(index='id',columns=keys,values='cost').loc[ids].to_numpy();hit=d.pivot(index='id',columns=keys,values='hit').loc[ids].to_numpy();F=x.loc[ids].full.to_numpy()
names=d.pivot(index='id',columns=keys,values='cost').columns.tolist()
domain=np.array([i.split(':')[0] for i in ids]);out=[]
for k,(train,test) in enumerate(StratifiedKFold(n_splits=5,shuffle=True,random_state=6909).split(F,domain)):
 for target in [.58,.60,.61,.62,.63]:
  c=cost[train].sum(0);h=hit[train].sum(0);eligible=np.flatnonzero(c<=(1-target)*F[train].sum())
  j=max(eligible,key=lambda j:(h[j],-c[j])) if len(eligible) else int(c.argmin())
  for i in test:out.append([ids[i],k,target,*names[j],cost[i,j],hit[i,j],F[i]])
r=pd.DataFrame(out,columns=['id','fold','target',*keys,'cost','hit','full']);r.to_csv('rescue_crossfit.csv.gz',index=False)
s=r.groupby('target')[['cost','hit','full']].sum();s['saving']=1-s.cost/s.full;s.to_csv('rescue_crossfit_summary.csv');print(s)
