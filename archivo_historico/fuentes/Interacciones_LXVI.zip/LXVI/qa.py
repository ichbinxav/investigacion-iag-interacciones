import pandas as pd,numpy as np
from certificate import Guard
d=pd.read_csv('../LXV/third.csv')
n=d.pivot(index='i',columns='method',values='tokens');v=d.pivot(index='i',columns='method',values='correct')
rng=np.random.default_rng(6604);rows=[]
for r in range(30):
 j=rng.permutation(n.index);c=j[:50];t=j[50:]
 for k in ['mix','mix512']:
  for metric,s in [('absolute',n.full-n[k]),('relative',1-n[k]/n.full)]:
   for alpha in [.001,.02,.05]:
    G=Guard(alpha)
    # Binary surrogate: score positive represents use reduced; loss event is full correct and reduced incorrect.
    tau=G.calibrate([(float(s[i]),0,0 if v.full[i] and not v[k][i] else 1) for i in c])
    reduce=s[t]>tau;ok=np.where(reduce,v[k][t],v.full[t]);tokens=np.where(reduce,n[k][t],n.full[t])
    rows.append([r,k,metric,alpha,tau,reduce.sum(),v.full[t].sum(),ok.sum(),sum((v.full[t]==1)&(ok==0)),1-tokens.sum()/n.full[t].sum()])
a=pd.DataFrame(rows,columns='split variant metric alpha use_above reduced base correct lost saving'.split());a['pass']=(a.lost==0)&(a.saving>.5);a.to_csv('qa.csv',index=False)
print(a.groupby(['variant','metric','alpha']).agg({'reduced':'mean','base':'mean','correct':'mean','lost':'mean','saving':'mean','pass':'sum'}).to_string())
