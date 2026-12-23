import pandas as pd,numpy as np
x=pd.read_csv('scores.csv');print(x.groupby(['mode','method']).agg({'AP':'mean','auc':'mean','hits1pct':'sum','positive':'sum','N':'sum'}))
a=pd.concat([x[x['mode']=='half'],pd.read_csv('variants.csv'),pd.read_csv('extra.csv')])
t=a.pivot(index='scene',columns='method',values='AP')
rng=np.random.default_rng(48)
for m in t:
 d=(t.contrast-t[m]).dropna().values
 print(m,'AP',round(t[m].mean(),5),'wins',sum(d>0),'diff CI',np.round(np.quantile(rng.choice(d,(10000,len(d))).mean(1),[.025,.975]),4))
s=pd.read_csv('sequence.csv');print(s.mean(),(s['first']!=s.first_g).sum(),1-s.opt.sum()/s.greedy.sum())
print(pd.read_csv('raw.csv').groupby('amp')[['n','detected','eligible']].sum())
print(pd.read_csv('planar.csv').groupby(['channel','method'])[['rmse','tv','mu']].mean())
print(pd.read_csv('coverage.csv').groupby('label')[['ok_class','ok_global']].mean())
for p in ['allbands','fullextra','extra','variants']:
 a=pd.read_csv(p+'.csv');print(p,a.groupby('method').agg({'AP':'mean','auc':'mean','hits1pct':'sum'}))
