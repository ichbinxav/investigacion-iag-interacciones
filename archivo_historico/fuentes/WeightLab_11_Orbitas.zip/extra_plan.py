"""Plan the five exploratory models and one duplicate end point from byte sizes."""
import json,hashlib
from pathlib import Path
import numpy as np
from analyze11 import P
def plans():
 ix=json.load(open('index.json'));q=ix['projections']
 n=sum(f[0] for f in ix['common'].values())+sum(f['low'] for f in q.values())
 p=['self_attn.'+z+'_proj' for z in 'kvoq']+['mlp.'+z+'_proj' for z in ('down','gate','up')]
 layers=range(22,27)
 def units(seq,by_matrix=False):
  for l,a in ([(l,a) for a in p for l in seq] if by_matrix else [(l,a) for l in seq for a in p]):
   k='model.layers.%d.%s'%(l,a)
   for i,inc in enumerate(q[k]['delta']):
    if inc:yield k,i,inc
 def mask(j):return {k:[int(b) for b in t['which'][j]] for k,t in q.items()}
 def physical(m):return n+sum(sum(d*y for d,y in zip(q[k]['delta'],x,strict=True)) for k,x in m.items())
 def record(code,m,cap):
  cost=physical(m)
  assert cost*8000<=P*cap
  assert all(s==hi[k] for k,s in m.items() if int(k.split('.')[2]) not in layers)
  return dict(name=code,bytes=cost,budget=cap/1000,bpw=cost*8/P,masks={k:''.join(str(v) for v in m[k]) for k in m if int(k.split('.')[2]) in layers})
 lo,hi=mask(14),mask(15)
 assert physical(lo)==ix['total'][14] and physical(hi)==ix['total'][15]
 results=[]
 for code,seq,together in [('3.9-att',layers,True),('3.9-swap',[22,25,24,23,26],False)]:
  m=mask(15)
  for k,i,d in units(layers):m[k][i]=0
  cash=(P*39//80)-physical(m)
  for k,i,d in units(seq,together):
   if cash>=d:m[k][i]=1;cash-=d
  results.append(record(code,m,3900))
 m=mask(14)
 for cap in (3925,3950,3975):
  cash=(P*cap//8000)-physical(m)
  for k,i,d in units(layers):
   if hi[k][i] and not m[k][i] and cash>=d:m[k][i]=1;cash-=d
  results.append(record('%.3f'%(cap/1000),m,cap))
 results.append(record('4.0-repeat',hi,4000))
 assert len({r['bytes'] for r in results})==6
 return results
if __name__=='__main__':
 a=plans()
 json.dump(a,open('extra_plan.json','w'),indent=1)
 for e in a:print(e['name'],e['bytes'],e['bpw'])
