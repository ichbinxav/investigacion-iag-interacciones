import pandas as pd,numpy as np
from scipy.stats import binomtest
rng=np.random.default_rng(61)
for i,m in [(4200,'boost'),(6200,'p995')]:
 a=pd.read_csv(f'results{i}.csv',keep_default_na=False)
 u=a[a.method=='full'].set_index('i');v=a[a.method==m].set_index('i')
 assert len(v)==len(u)==100
 print(m,'changed',sum(u.pred!=v.pred),'wins',sum(u.em<v.em),'loss',sum(u.em>v.em),'saving',1-v.tokens.sum()/u.tokens.sum())
 for col in ['em','f1']:
    delta=(v[col]-u[col]).values
    print(col,u[col].mean(),v[col].mean(),np.quantile(rng.choice(delta,(10000,len(delta))).mean(1),[.025,.975]))
d=pd.read_csv('audit.csv');cost=pd.read_csv('controller.csv').seconds.sum()/3600
for m in ['bm25','lx','p995','p99','top3']:
 print(m,d[m].sum(),binomtest(int(d[m].sum()),len(d)).proportion_ci(),d[m+'_t'].sum())
for price in [.01,.1,1,2,10]:
 gross=(d.total-d.p995_t).sum()*price/1e6
 print('price gross cpu net before risk budget per missing case',price,gross,cost,gross-cost,(gross-cost)/5)
s=pd.read_csv('extended.csv');print(s.groupby('m').size(),s.wrong.sum(),s.abstain.sum(),s.m.mean())
