from hybrid import Hybrid
import pandas as pd,pyarrow.parquet as pq
e=Hybrid();d=pd.read_csv('routes.csv').merge(pd.read_csv('hybrid.csv'),how='left')
for j,(source,start) in enumerate([('/tmp/wiki.parquet',7500),('/mnt/data/hp4.parquet',6200)]):
 for k,s in enumerate(pq.read_table(source).slice(start,30).to_pylist()):
  r=d[(d.domain==j)&(d.i==start+k)].iloc[0]
  q=s['question'];t=s['context']['title'];b=[''.join(x) for x in s['context']['sentences']]
  z=e.plan(q,t,b,approved=True,threshold=.5)
  assert z['tokens']==(r.hybrid if r.p_hot>=.5 else r.wiki)
  g=set(s['supporting_facts']['title'])
  assert int(g<={t[l] for l in z['indices']})==(r.hit if r.p_hot>=.5 else r.wiki_ok)
print('120 checks passed')
