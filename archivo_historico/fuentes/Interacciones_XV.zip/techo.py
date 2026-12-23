import pandas as pd
a=pd.concat(pd.read_csv('%02d.parquet.csv'%m) for m in range(3,11))
for keys in [['s'],['s','dist']]:
 z=a.groupby(keys+['y']).n.sum().unstack(fill_value=0)
 print(keys,z.sum().sum(),z[z[1]>0].sum().sum(),z[(z[1]>0)&(z[0]>0)].sum().sum())
for t in [10,20,30,40,50,60,70]:
 print(t,a.n[a.s>=t].sum(),a.n[(a.y==1)&(a.s<t)].sum())
