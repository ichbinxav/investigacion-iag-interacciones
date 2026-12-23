import numpy as np,pandas as pd,json,collections
v=np.load('unrestricted.npz')['idx'];p=pd.read_csv('probe_predictions.csv')
for j,k in enumerate(['full','short','zero']):
 a=v[j,400:];y=p.gold.values[400:];valid=np.isin(a,[10,12])
 print(k,'correct',sum(a==np.where(y,10,12)),'invalid',sum(~valid),'common ids',collections.Counter(a).most_common(5))
 print('confusion',pd.crosstab(y,p[k].values[400:]))
 assert ((a[valid]==10)==p[k].values[400:][valid]).all()
