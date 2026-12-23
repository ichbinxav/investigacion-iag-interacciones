import pandas as pd,numpy as np
x=pd.read_csv('final.csv')
print(x.groupby('block').agg({'cost':['mean','max'],'multi':'mean','fallback':'value_counts'}) if False else x.groupby('block').mean())
print(x.groupby('block').cost.max(),x.groupby('block').fallback.value_counts())
a,b=x.groupby('block').mean().values[:,2:4]
print('ahorro, equilibrio',1-b[1]/a[1],1+(a[1]-b[1])/(b[0]-a[0]))
z=x.pivot_table(index='seed',columns='block',values='cost')
r=np.random.default_rng(550)
v=z.values[r.integers(0,len(z),(10000,len(z)))].mean(1)
print(np.quantile(1-v[:,1]/v[:,0],[.025,.975]))
