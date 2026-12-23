import pandas as pd,numpy as np
x=pd.read_csv('archive/scores.csv');u=pd.read_csv('archive/dense.csv')
x=x[x.method=='adaptive'].merge(u[u.method=='uniform'][['name','uncertainty']],on='name')
x['ratio']=x.rmse/(1+x.uncertainty)
def q(t):return np.sort(t)[int(np.ceil(.95*(len(t)+1)))-1]
c=x[x.set=='v0'];s=x[x.set=='v1'].copy()
s['global']=q(c.ratio)*(1+s.uncertainty);s['class']=s.label.map(c.groupby('label').ratio.apply(q))*(1+s.uncertainty)
for k in ['global','class']:s['ok_'+k]=s.rmse<=s[k]
s[['name','label','rmse','global','class','ok_global','ok_class']].to_csv('coverage.csv',index=False)
