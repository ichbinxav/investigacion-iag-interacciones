import pandas as pd,numpy as np
from scipy.stats import beta
d=pd.read_csv('routes.csv');h=pd.read_csv('hotpot_prior_replay.csv').query("method=='cal'").sort_values('i')
assert len(d)==3205 and not d.duplicated(['domain','i']).any()
assert (h.i.values==d[d.domain==1].i.values).all()
def ci(k,n):return (beta.ppf(.025,k,n-k+1),beta.ppf(.975,k+1,n-k))
for policy in ['auto','known','prior']:
 j=(d.p_hot>=.5) if policy=='auto' else d.domain==1
 ts=np.where(j,d.hot,d.wiki);hit=np.where(j,d.hot_ok,d.wiki_ok)
 if policy=='prior':ts[j]=h.tokens;hit[j]=h.hit
 rng=np.random.default_rng(6501)
 boot=[]
 for _ in range(2000):
  a=np.r_[rng.integers(0,2000,2000),rng.integers(2000,3205,1205)]
  boot.append(1-ts[a].sum()/d.full.values[a].sum())
 print(policy,ts.sum(),1-ts.sum()/d.full.sum(),np.quantile(boot,[.025,.975]),hit.sum(),hit.mean(),ci(hit.sum(),len(hit)))
 if policy=='auto':
  print('full retries if evidence missing known',1-(ts.sum()+d.full.values[hit==0].sum())/d.full.sum())
  print('other costs that remove >50% input savings',d.full.sum()/2-ts.sum())
  print('threshold cache fallback',np.mean(np.maximum(d.p_hot,1-d.p_hot)<.9))
