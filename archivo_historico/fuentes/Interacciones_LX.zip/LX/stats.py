import numpy as np,pandas as pd
from scipy.stats import binomtest
a=pd.read_csv('heldout.csv')
p=a.pivot(index='id',columns='method',values='evidence')
for b in ['bm25','title']:
 v=p.link-p[b];print(b,'wins losses ties', (v>0).sum(),(v<0).sum(),(v==0).sum(),'paired p illustrative',binomtest(int((v>0).sum()),int((v!=0).sum())).pvalue)
for name,g in a.groupby('method'):print(name,1-g.tokens.sum()/g.full.sum())
d=pd.read_csv('adaptive.csv')
print(d.groupby('k').mean())
print(d.groupby(['m','k']).size())
h=np.load('head_results.npz')
a=h['loss'].reshape(9,41,24).mean(2)
i=[j for j in range(17,41) if j not in (18,34)]
r=np.random.default_rng(60).choice(i,(10000,len(i)),True)
for j,n in enumerate(h['names']):
 b=0 if j==0 else (1 if j<=4 else 5);delta=a[j]-a[b]
 print(n,'PPL',np.exp(a[j,i].mean()),'vs near %',100*np.expm1(delta[i].mean()),'95%',100*np.expm1(np.quantile(delta[r].mean(1),[.025,.975])))
