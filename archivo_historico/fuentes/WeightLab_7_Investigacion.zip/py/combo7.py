"""Combine pairwise eliminations with reduced costs on the fixed-length gain menu."""
import json,numpy as np
from threadpoolctl import threadpool_limits
from prune7 import run
from tangent7 import restrict
tag='pkg25_joint'
a=np.array(json.load(open('head_'+tag+'.json'))['choices'])
d=np.load('mass_'+tag+'.npz');Z,H=d['Z'],d['H']
g,k,t=Z.shape
r=restrict(Z,H,a)
idx=np.repeat(a[:,None],k,1)
for j,row in enumerate(r['remaining']):idx[j,row]=row
with threadpool_limits(1):
 s=run(Z[np.arange(g)[:,None],idx],H[np.arange(g)[:,None],idx],np.ones((g,k)),g,a,rounds=8,verbose=True)
json.dump(s,open('combo7.json','w'))
