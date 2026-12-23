import pandas as pd
for name in ['trials','grid','validation']:
 x=pd.read_csv(name+'.csv')
 print(name,len(x),x.groupby('weight' if name=='trials' else 'method').agg({'wrong':['sum','size'],'abstain':'sum','ms':['median','mean','max']}))
 if name=='validation':print(x.groupby('k').agg({'ms':'median','wrong':'sum','abstain':'sum'}),x.ms.quantile([.50,.95,.99]))
a=pd.read_csv('transfer.csv')
for name,g in a.groupby('data'):
 times=lambda h:h.groupby('method').ms.median().drop('sum')
 sel=times(g[g.seed<5]).idxmin()
 print(name,sel,times(g[g.seed>=5]).to_dict())
print(a.groupby('method').wrong.sum())
