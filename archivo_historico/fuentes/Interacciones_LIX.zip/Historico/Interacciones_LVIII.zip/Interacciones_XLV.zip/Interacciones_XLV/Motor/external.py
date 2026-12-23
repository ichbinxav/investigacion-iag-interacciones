import pandas as pd,numpy as np,sys
source=sys.argv[1]
if source=='opsd':
 col='DE_load_actual_entsoe_transparency';t='utc_timestamp'
else:col='PJME_MW';t='Datetime'
x=pd.read_csv('external.csv',usecols=[t,col])
x.index=pd.to_datetime(x[t],utc=True)
a=x[~x.index.duplicated(keep='first')][col].sort_index().asfreq('h')
cut=a.loc['2015'].quantile(.975)
b=pd.DataFrame({'x':a.shift(168),'z':a}).loc['2016':]
groups=[b.iloc[i:i+128] for i in range(0,len(b)-127,128) if b.iloc[i:i+128].notna().all().all()]
data=pd.concat(groups)
v=np.column_stack([data.x,(data.z>cut).astype(float)]).astype('<f8')
print(source,cut,len(data),len(groups),int(v[:,1].sum()),data.index.min(),data.index.max())
v.tofile('series.bin')
np.random.default_rng(431).permutation(v,axis=0).tofile('shuffled.bin')
