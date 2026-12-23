import pandas as pd
for f in ['paired','confirm','final']:
 a=pd.read_csv(f+'.csv');print(f,a.groupby('m').agg({'ms':['size','median','mean','max'],'abstain':'sum','wrong':'sum'}));print(a.groupby('m').ms.quantile([.95,.99]))
a=pd.read_csv('compute.csv')
print(a.groupby(['task','method']).ms.median().unstack())
print(a[a['mode']=='clean'].groupby(['task','method']).ms.median().unstack())
print(a.groupby('method').wrong.sum(),a.process_peak_KiB.max())
