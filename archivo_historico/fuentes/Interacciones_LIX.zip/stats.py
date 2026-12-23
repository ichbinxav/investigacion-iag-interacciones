import pandas as pd
for f in ['fast','lp','feasible']:
 a=pd.read_csv(f+'.csv');print(f,a.groupby(['m','k'] if f!='feasible' else 'k').sum(numeric_only=True));print(a.ms.quantile([.5,.95]))
a=pd.read_csv('compute.csv')
for mode in ['clean','burst','hidden']:print(mode,a[a['mode']==mode].groupby(['task','method']).ms.median().unstack())
