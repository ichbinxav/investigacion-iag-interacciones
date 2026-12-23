"""Portable, frozen configurations (all chosen as exploratory candidates); no oracle-built plans."""
import numpy as np,pandas as pd,gzip,csv,json,hashlib
from pathlib import Path
src=Path('/mnt/data/Leonardo_LXVIII')
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
a=pd.read_csv('new_plans.csv.gz');a=a[(a.model=='hybrid')&(a.anchor==0)]
f=pd.read_csv('ensemble_cf.csv.gz')
b=pd.read_csv('alldoc_plans.csv.gz')
plans={}
def add(name,rows,key):
 assert len(rows)==3205
 for r in rows.itertuples():plans.setdefault(key(r),{})[name]=json.loads(r.plan)
k=lambda r:r.domain+':'+str(r.i)
add('E',a[a.rule==5],k)
add('F',a[a.rule==10],k)
add('G',f[np.isclose(f.target,.60)],lambda r:r.id)
add('H',a[a.rule==3],k)
add('I',a[a.rule==20],k)
add('J',b[b.rule==30],k)
if Path('rescue_summary.csv').is_file():
 # Grid chosen retrospectively, not an independent experiment; test generative results separately.
 best=pd.read_csv('rescue_summary.csv').query('saving>=.60').sort_values(['hit','saving'],ascending=False).iloc[0]
 rr=pd.read_csv('rescue_plans.csv.gz');sel=rr[(rr.base==best.base)&(rr.rescue==best.rescue)&(rr.type==best.type)&(rr.cap==best.cap)]
 add('K',sel,lambda r:r.id)
 print('K retrospective selection',best.to_dict())
 if Path('rescue_crossfit.csv.gz').is_file():
  folds=pd.read_csv('rescue_crossfit.csv.gz');folds=folds[np.isclose(folds.target,.60)]
  sel=folds[['id','base','rescue','type','cap']].merge(rr,on=['id','base','rescue','type','cap'],validate='one_to_one')
  add('L',sel,lambda r:r.id)
methods=sorted(next(iter(plans.values())))
with gzip.open('extra_plans.jsonl.gz','wt') as f:
 for k,r in sorted(plans.items()):
  assert sorted(r)==methods
  f.write(json.dumps(dict(id=k,plans=r))+'\n')
assert len(plans)==3205
json.dump(dict(base_sha256=sha(src/'questions.jsonl.gz'),evaluator_sha256=sha(src/'evaluate.py'),methods=methods),open('extra_config.json','w'),indent=2)
print('frozen configs',methods)
