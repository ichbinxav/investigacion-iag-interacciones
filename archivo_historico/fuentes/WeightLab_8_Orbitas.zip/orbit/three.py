"""Exploratory post-hoc grouping by the common 63 sampling intervals."""
import json,numpy as np
from pathlib import Path
eps={};sums={};count=np.zeros(63);acc={};T=0
for split,stride in [('base_fresh7',1),('new8',2),('last70',1)]:
 for tag in ['pkg3','safe']:
    q=json.loads(Path(f'70_{tag}_{split}.json').read_text())
    assert q['sha256']==json.load(open(f'70_{tag}_new8.json'))['sha256']
    assert len(q['loss'])==len(count[::stride])
    if tag not in sums:sums[tag]=np.zeros(63);acc[tag]=0
    sums[tag][::stride]+=q['loss'];acc[tag]+=q['count']*q['accuracy']
 count[::stride]+=1;T+=q['count']
 D=sums['pkg3']-sums['safe']
 ix=np.random.default_rng(8149).integers(0,63,(30000,63))
 boot=np.expm1(D[ix].sum(1)/count[ix].sum(1))*100
 eps[split]=dict(cumulative_tokens=T,approx3=np.exp(sums['pkg3'].sum()/count.sum()),approx4=np.exp(sums['safe'].sum()/count.sum()),pct=100*np.expm1(D.sum()/count.sum()),CI=np.percentile(boot,[2.5,97.5]).tolist(),acc={k:v/T for k,v in acc.items()})
print(eps);json.dump(eps,open('three.json','w'),indent=2)
