import numpy as np,pandas as pd
a=pd.read_csv('external_result.csv')
print(a.groupby('shuffle').sum().to_string())
z=a[a.shuffle==0]
g=z.groupby(z.id//8)[['moment6','turbo']].sum().values
p=np.random.default_rng(430)
r=g[p.integers(len(g),size=(50000,len(g)))].sum(axis=1)
d=g[:,0]-g[:,1]
s=p.choice([-1,1],(50000,len(g)))@d
print('clusters',len(g),'effect',1-z.turbo.sum()/z.moment6.sum(),'CI',np.quantile(1-r[:,1]/r[:,0],[.025,.975]),'p',(1+(abs(s)>=abs(d.sum())).sum())/50001)
