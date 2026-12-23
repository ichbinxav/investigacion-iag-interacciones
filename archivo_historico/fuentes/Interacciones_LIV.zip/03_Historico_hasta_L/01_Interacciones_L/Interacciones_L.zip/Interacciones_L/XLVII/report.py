import pandas as pd,numpy as np
x=pd.read_csv('scores.csv');c=pd.read_csv('dense.csv')
x=pd.concat([x,c.merge(x[['name','set']].drop_duplicates())])
def tab(d):
 a=d.pivot(index='name',columns='method',values='rmse')
 b=d.pivot(index='name',columns='method',values='angle')
 print(len(a),d.groupby('method')[['rmse','angle','peak']].mean().round(5))
 for k in a:
    diff=a.adaptive-a[k];ok=(diff<=0)&(b.adaptive<=b[k])
    print(k,ok.sum(),round(100*(1-a.adaptive.mean()/a[k].mean()),3),round(100*(1-b.adaptive.mean()/b[k].mean()),3))
for m in [x.set=='test',x.set!='test']:tab(x[m])
a=x[x.method=='adaptive'].merge(c[c.method=='uniform'][['name','uncertainty']],on='name',suffixes=['_old',''])
def score(a):return a.rmse/(a.uncertainty+1)
cal=a[a.set=='v0'];test=a[a.set=='v1']
t=np.sort(score(cal))[int(np.ceil(.95*(len(cal)+1)))-1]
print('calibration',t,'coverage',sum(score(test)<=t),len(test),'mean upper',t*(test.uncertainty+1).mean())
print('by label');print(test.assign(hit=score(test)<=t).groupby('label').hit.mean())
tab(pd.read_csv('geo.csv'))
print(pd.read_csv('rare.csv').drop(columns=['name','band']).groupby('type').sum())
print(pd.read_csv('matched.csv').groupby('method').mean(numeric_only=True))
print(pd.read_csv('guard.csv').assign(hit=lambda d:d.response>.1).groupby('type').hit.sum())
print(pd.read_csv('weighted.csv').assign(hit=lambda d:d.response>.1).groupby('type').hit.sum())
