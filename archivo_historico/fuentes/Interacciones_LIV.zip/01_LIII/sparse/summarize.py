import pandas as pd,numpy as np
from scipy.stats import binomtest
from fractions import Fraction
from math import comb
r=Fraction(sum(comb(13,j)*3**j for j in range(5)),4**13)
print('R',r,float(r));assert r<Fraction(1,1000)
tab=[]
for n in ['dev','compare','test','erase','extra']:
    d=pd.read_csv(n+'.csv')
    d['accepted_err']=d.linf.where(d.accepted==1)
    d['ms']=1000*d.seconds
    d['study']=n
    tab.append(d)
a=pd.concat(tab)
s=a.groupby(['study','method','k','t','groups','risk','mode']).agg(N=('good','size'),OK=('good','sum'),incorrect=('bad','sum'),exact_raw=('correct_raw','sum'),fp=('fp','sum'),fn=('fn','sum'),mean_linf_accept=('accepted_err','mean'),mean_linf_all=('linf','mean'),ms=('ms','median')).reset_index()
s['abstain']=s.N-s.OK-s.incorrect
s.to_csv('summary.csv',index=False)
print(s.groupby(['study','method','k','t'])[['N','OK','incorrect','exact_raw','abstain']].sum())
u=a.query('study=="test" and k==47').set_index('seed')
v=a.query('study=="erase"').set_index('seed')
q=v.good-u.good
i,j=sum(q==1),sum(q==-1)
print(i,j,binomtest(i,i+j).pvalue,'diff',q.mean())
for n in ('erase','extra'):
 b=a.query('study==@n')
 print(n,b.groupby('mode').good.sum(),b.seconds.median(),b[b.good==1].linf.mean(),b[b.good==1].linf.max())
