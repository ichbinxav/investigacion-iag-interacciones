"""Exploratory continuous maximum measurements. Interval error model."""
import numpy as np,pandas as pd
def locate(n,measure,theta,eps):
 y=np.zeros(n,dtype=int)
 def visit(i,j):
    v=measure(i,j)
    if v+eps<=theta:return
    if j-i==1:y[i]=1 if v-eps>theta else -1;return
    m=(i+j)//2;visit(i,m);visit(m,j)
 visit(0,n)
 return y
if __name__=='__main__':
 a=pd.read_csv('external.csv',usecols=['utc_timestamp','DE_load_actual_entsoe_transparency'])
 a.index=pd.to_datetime(a.utc_timestamp,utc=True)
 x=a.iloc[:,-1] if a.columns[-1]!='utc_timestamp' else a.iloc[:,0]
 x=x[~x.index.duplicated()].sort_index().asfreq('h')
 t=x.loc['2015'].quantile(.975);v=x.loc['2016':];v=v.to_numpy()
 arr=np.array([v[i:i+128] for i in range(0,len(v)-127,128) if np.isfinite(v[i:i+128]).all()])
 np.save('load.npy',arr)
