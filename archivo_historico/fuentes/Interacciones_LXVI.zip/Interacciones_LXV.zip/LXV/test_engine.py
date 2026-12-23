from engine import Engine
import pandas as pd,pyarrow.parquet as pq,numpy as np
e=Engine();d=pd.read_csv('routes.csv')
for j,(source,start) in enumerate([('/tmp/wiki.parquet',7500),('/mnt/data/hp4.parquet',6200)]):
 for k,s in enumerate(pq.read_table(source).slice(start,25).to_pylist()):
  q=s['question'];t=s['context']['title'];b=[''.join(x) for x in s['context']['sentences']]
  r=d[(d.domain==j)&(d.i==start+k)].iloc[0];assert abs(e.probability(q)-r.p_hot)<1e-8
  assert e.plan(q,t,b)['mode']=='full'
  for domain in ['wiki','hot']:
   assert e.plan(q,t,b,domain,True)['tokens']==min(r[domain],r.full)
  assert e.plan(q,t,b,None,True,.9,2,1,1)['mode']=='full'
print('250 checks passed')
