"""Private offline reader for the experiment."""
import json,numpy as np
from pathlib import Path
def get(name):return json.load(open(name+'12.json'))
def export():
 r=get('results');eff=get('effective');pl=get('plans');d=np.load('features12.npz');x=d['stats'];n=d['n'];l=d['layer']
 cost=x[:,:,0].astype('i8');meta=get('bytes');head={k:v['fixed'] for k,v in meta['body'].items()}
 data=dict(results=r,extra=eff['info'],blocks={},wide=get('wide')['bands'],curve=json.load(open('transferlaw.json')),law=get('law')['fit'],cert=get('certify')['models'])
 for c,t in pl['models'].items():
  bits=np.array(list(map(int,t['mask'])))
  rr=[]
  for j in range(28):
   sel=l==j
   z=int(cost[sel,bits[sel]].sum())+sum(a for k,a in head.items() if k.startswith(f'model.layers.{j}.'))
   rr.append([z,8*z/int(n[sel].sum()),int(bits[sel].sum()),int(((cost[:,1]-cost[:,0])*bits*sel).sum())])
  assert sum(v[0] for v in rr)+sum(a[0] for a in meta['common'].values())==t['bytes']
  data['blocks'][c]=rr
 html=Path('explorer12.tpl').read_text().replace('__DATA12__',json.dumps(data,ensure_ascii=False,allow_nan=False).replace('</','<\\/'))
 Path('WeightLab_12_Orbitas.html').write_text(html)
if __name__=='__main__':export()
