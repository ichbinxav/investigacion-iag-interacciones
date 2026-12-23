import pandas as pd,numpy as np
x=pd.read_csv('shared.csv')
rng=np.random.default_rng(50)
for c in [0,1]:
 a=x[x.ch==c].pivot(index=['bg','fl'],columns=['method','m'],values='loss')
 for k in [40,42,46,48,56]:
    for j in [('cert',256),('power',k),('cake',k)]:
        diff=a['cert',k]-a[j]
        ci=np.quantile(rng.choice(diff,(10000,len(diff))).mean(1),[.025,.975])
        print(c,k,j,'rmse',round(a['cert',k].mean(),5),'win',sum(diff< -1e-8),'tie',sum(abs(diff)<=1e-8),'CI',np.round(ci,5))
print(x[x.m.isin([42,56,256])].groupby(['m','method']).us.median())
print('both')
a=x[x.method=='cert'].pivot(index=['bg','fl','ch'],columns='m',values='loss');print(a.le(a[256],axis=0).groupby(level=[0,1]).all().sum())
print('front');print(pd.read_csv('frontfit.csv').query("m==42"))
d=pd.read_csv('local.csv')
print(d.groupby('size')[['detect','raw_in_bound','cert_positions','false_positions']].sum());print(d.fit.value_counts())
n=pd.read_csv('cal.csv')
print(n.groupby(['m','ch','amp']).agg({'detect':'sum','correct_position':'sum','false_alarm':'sum','certifiable':'sum'}))
print(n.drop_duplicates(['m','ch','bg','fl']).assign(over=lambda t:t.maximum>t['bound']).groupby(['m','ch']).over.sum())
