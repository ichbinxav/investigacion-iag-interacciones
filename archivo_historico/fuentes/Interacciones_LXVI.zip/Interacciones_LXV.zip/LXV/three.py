import pandas as pd,numpy as np
from scipy.stats import binomtest
d=pd.read_csv('cascade.csv');g=d.gold.to_numpy();base=(d.full.to_numpy()>0)==g
out=[]
for k in ['loss','disagree']:
 for m in ['loss','disagree']:
  a=d['zero'+k].to_numpy();b=a&d['short'+m].to_numpy()
  pred=np.where(b,d.full,np.where(a,d.short,d.zero))>0
  good=pred==g
  gain=int((good&~base)[400:].sum());lost=int((base&~good)[400:].sum())
  n=21*1600+45*a[400:].sum()+117*b[400:].sum()
  out.append([k,m,a[400:].sum(),b[400:].sum(),good[400:].sum(),gain,lost,n,1-n/187200,binomtest(gain,gain+lost).pvalue if gain+lost else 1])
df=pd.DataFrame(out,columns='first second mid long correct gained lost tokens saving p'.split());df.to_csv('three.csv',index=False);print(df.to_string(index=False))
