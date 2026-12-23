import json,sys,math
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);report=[];rng=np.random.default_rng(22)
for family in sorted((root/'test').glob('*')):
 if not family.is_dir():continue
 vals=[]
 for p in family.glob('*/result.json'):
  r=json.load(open(p));r['tag']=p.parent.name;vals.append(r)
 refs=[r for r in vals if r['tag'].startswith('control') or 'AWQ' in r['tag'] or 'GPTQ' in r['tag']];cands=[r for r in vals if r['tag'].startswith('b')];external=[r for r in refs if 'AWQ' in r['tag'] or 'GPTQ' in r['tag']]
 for r in cands:
  a=np.array(r['window_nll']);vs=[]
  for ref in refs:
   assert r['test_sha256']==ref['test_sha256'],'tokenizer or split mismatch';d=a-np.array(ref['window_nll']);idx=rng.integers(len(d),size=(10000,len(d)));boots=100*np.expm1(d[idx].mean(1));vs.append({'reference':ref['tag'],'delta_pct':float(100*np.expm1(d.mean())),'upper_bonferroni_pct':float(np.quantile(boots,1-.05/max(1,len(refs)*len(cands))))})
  report.append({'family':family.name,'tag':r['tag'],'bits':r['effective_bits'],'ppl':r['ppl'],'controls':vs,'external_controls_present':len(external),'point_pass':bool(vs) and all(v['delta_pct']<2 for v in vs),'statistical_pass':bool(vs) and all(v['upper_bonferroni_pct']<2 for v in vs),'full_target':r['effective_bits']<=2.5 and bool(external) and bool(vs) and all(v['upper_bonferroni_pct']<2 for v in vs)})
print(json.dumps(report,indent=2));(root/'summary.json').write_text(json.dumps(report,indent=2))
