from engine import Engine
from sdk import predict
from retrieval import pq,parts,features
from select62 import length,prompt,choose
import json,numpy as np,pandas as pd,time
class Hybrid(Engine):
 def __init__(self):
  super().__init__()
  self.model=json.load(open('fit/selector.json'))
  import os
  if os.path.exists('fit/cut.json'):self.cut=json.load(open('fit/cut.json'))
 def score(self,q,t,d):
  _,z=self.h.select(q,t,d)
  return np.sqrt(predict(self.model,features(q,t,d)[0])*z) if z is not None else np.ones(len(d))
 def select_hot(self,q,t,d):
  return choose(self.score(q,t,d),t,self.cut)
if __name__=='__main__':
 E=Hybrid();p=pq.read_table('/mnt/data/hp4.parquet');s=[]
 for row in p.slice(3200,1000).to_pylist():
  q,t,d=parts(row);s.append(min(E.score(q,t,d)[np.isin(t,row['supporting_facts']['title'])]))
 E.cut=float(sorted(s)[4]);print('cut',E.cut,flush=True);json.dump(E.cut,open('fit/cut.json','w'))
 routes=pd.read_csv('routes.csv');out=[]
 for domain,rows in [(0,pq.read_table('/tmp/wiki.parquet').slice(7500,2000).to_pylist()),(1,p.slice(6200,1205).to_pylist())]:
  for (_,v),row in zip(routes[routes.domain==domain].iterrows(),rows):
   if domain==0 and v.p_hot<.5:continue
   q,t,d=parts(row);ts=time.process_time();j=E.select_hot(q,t,d);cpu=time.process_time()-ts
   out.append([domain,int(v.i),length(prompt(q,d,j)),int(set(row['supporting_facts']['title'])<={t[k] for k in j}),cpu])
 z=pd.DataFrame(out,columns=['domain','i','hybrid','hit','cpu']);z.to_csv('hybrid.csv',index=False)
 r=routes.merge(z,on=['domain','i'],how='left')
 ref=pd.read_csv('hotpot_prior_replay.csv').query("method=='cal'").sort_values('i');w=r[r.domain==1]
 print('match',sum((w.hybrid.values==ref.tokens.values)&(w.hit.values==ref.hit.values)),len(ref))
 for name,use in [('auto',r.p_hot>=.5),('known',r.domain==1)]:
  n=np.where(use,r.hybrid,r.wiki);hit=np.where(use,r.hit,r.wiki_ok);cpu=np.where(use,r.cpu,r.cpu_wiki).sum()+(r.cpu_route.sum() if name=='auto' else 0)
  print(name,n.sum(),hit.sum(),1-n.sum()/r.full.sum(),cpu)
  for cache in [0,.5,.8]:
   cost=r.full*(1-.9*cache);red=np.minimum(n,cost)
   print(cache,'gate',1-(red.sum()*2e-6+cpu/3600)/(cost.sum()*2e-6),'hit',np.where(n<cost,hit,1).sum())
