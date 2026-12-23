"""Audit recovered constrained 7B logits. No claim of open generation or API savings."""
import json,numpy as np,pandas as pd,math
from scipy.stats import binomtest
p=json.load(open('plan.json'));d=json.load(open('words.json'))
z=np.load('logits.npz');y=np.array([v[1] for v in d['words']])
m={k:z[k][:,0]-z[k][:,1] for k in ['full','short','zero']}
a={k:(v>0).astype(int) for k,v in m.items()};bad=(a['full']==y)&(a['short']!=y)
cal=slice(0,400);test=slice(400,None)
tau=max([0.]+np.abs(m['short'][cal][bad[cal]]).tolist())
tau_cons=max([0.]+np.abs(m['short'][cal][a['full'][cal]!=a['short'][cal]]).tolist())
cut={'cascade':tau,'conservative':tau_cons}
data=pd.DataFrame({'word':[v[0] for v in d['words']],'gold':y,**{k+'_margin':v for k,v in m.items()},**a})
for k,th in cut.items():
 retry=np.abs(m['short'])<=th
 data[k]=np.where(retry,a['full'],a['short']);data[k+'_retry']=retry
print('thresholds',tau,tau_cons)
P={k:len(pre) for k,pre,w in p};rows=[]
for name,sl in [('calibration',cal),('test',test),('descriptive',slice(None))]:
 b=data.iloc[sl];n=len(b);base=(b.full==b.gold)
 for k in ['full','short','zero','cascade','conservative']:
  c=b[k]==b.gold; wins=int((c&~base).sum());lost=int((~c&base).sum())
  retry=int(b[k+'_retry'].sum()) if k in cut else 0
  calls=n+retry;pref=n*P['short']+retry*P['full'] if k in cut else n*P[k]
  tokens=pref+calls
  full=n*(P['full']+1);out=calls
  # Each fixed-prefix stream starts cold, then perfect cache reuse of prefix.
  cache=(max(0,n-1)*P['short']+max(0,retry-1)*P['full']) if k in cut else max(0,n-1)*P[k]
  basecache=(n-1)*P['full'];price=lambda t,o,h,disc:t-disc*h+4*o
  p0=price(full,n,0,0);p1=price(full,n,basecache,.9)
  rows.append(dict(split=name,method=k,n=n,correct=int(c.sum()),wins=wins,lost=lost,retry=retry,input=tokens,output=out,token_saving=1-tokens/full,cost_no_cache_saving=1-price(tokens,out,0,0)/p0,cost_90pct_cache_saving=1-price(tokens,out,cache,.9)/p1,p=binomtest(wins,wins+lost).pvalue if wins+lost else 1))
print(pd.DataFrame(rows).to_string(index=False))
for k in ['wiki_full','wiki_mix']:print(k,'input',P[k],'yes/no logits',z[k].tolist(),'prediction','yes' if z[k][0,0]>z[k][0,1] else 'no')
data.to_csv('sentiment_individual.csv',index=False);pd.DataFrame(rows).to_csv('sentiment_summary.csv',index=False)
