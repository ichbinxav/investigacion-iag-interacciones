import os,json,time,math,sys
import numpy as np,pandas as pd,pyarrow.parquet as pq
from sdk import Core,predict
from select62 import calc,prompt,length
from retrieval import parts
from frontier64 import optimal,greedy,objective,scores
core=Core()
def get(s):
 q,t,d=parts(s);gold=np.isin(t,s['supporting_facts']['title']);n=len(d)
 if n<2 or n>10 or len(set(t))!=n:
  return q,t,d,gold,None
 x,p,a,b=calc(q,t,d);v=predict(core.doc,x);w=predict(core.pair,p);w/=sum(w)
 z=np.bincount(a,w,minlength=n)+np.bincount(b,w,minlength=n)
 u=np.sqrt(v*z);c=np.array([max(1,length(k)) for k in d])
 order,mass,opt=optimal(w,a,b,c)
 marg=np.argsort(-z).tolist();gr=greedy(w,a,b,c,mass)
 union=list(dict.fromkeys(int(j) for k in np.argsort(-w) for j in (a[k],b[k])))
 orders=dict(dp=order,greedy=gr,union=union,marginal=marg,ratio=np.argsort(-z/c).tolist())
 sc={k:scores(o,mass) for k,o in orders.items()};sc['pair']=-z;sc['mix']=-u
 costs={k:objective(o,mass,c) for k,o in orders.items()}
 return q,t,d,gold,(sc,costs,u)
def threshold(cal,alpha=.005):
 r={k:[] for k in ['dp','greedy','union','marginal','ratio','pair','mix']}
 for s in cal:
  q,t,d,g,info=get(s)
  if info is not None and g.any():
   for k,v in info[0].items():r[k].append(float(max(v[g])))
 return {k:sorted(v)[min(len(v),math.ceil((len(v)+1)*(1-alpha)))-1] for k,v in r.items()}
def run(domain,source,cal,test):
 p=pq.read_table(source);h=threshold(p.slice(*cal).to_pylist());print(domain,h,flush=True)
 with open(domain+'_plans.jsonl','w') as f,open(domain+'_results.csv','w') as g:
  g.write('i,method,tokens,hit,docs,expected_cost,selector_wall\n')
  for i,s in enumerate(p.slice(*test).to_pylist(),test[0]):
   start=time.perf_counter();q,t,d,b,info=get(s);sec=time.perf_counter()-start;all_=list(range(len(d)));sets={'full':all_}
   if info is None:sets.update({k:all_ for k in [*h,'lxii']});costs={}
   else:
    sc,costs,u=info
    sets['lxii']=sorted(set(np.flatnonzero(u>=core.cut).tolist()+np.argsort(-u)[:2].tolist()))
    for k,v in sc.items():sets[k]=sorted(set(np.flatnonzero(v<=h[k]).tolist()+np.argsort(v,kind='stable')[:2].tolist()))
   for k,j in sets.items():g.write(f'{i},{k},{length(prompt(q,d,j))},{int(set(np.flatnonzero(b))<=set(j))},{len(j)},{costs.get(k,0)},{sec}\n')
   f.write(json.dumps([i,sets])+'\n')
   if i%100==0:print(domain,i,flush=True);f.flush();g.flush()
 d=pd.read_csv(domain+'_results.csv');print(d.groupby('method')[['tokens','hit','docs','expected_cost']].sum(),flush=True)
if __name__=='__main__':
 run('wiki','/tmp/wiki.parquet',(4000,750),(7500,2000))
 run('hotpot','/mnt/data/hp4.parquet',(3200,1000),(6200,1205))
