"""After GPU inference, analyze REAL generated answers; charge all calls.
No oracle label is used for the calibrated policy on its evaluation split.
Oracle output only describes a retrospective finite-family limit."""
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np
def load(path):
 with open(path) as f:
  rows=[json.loads(l) for l in f if l.strip()]
 d={x['id']:x for x in rows};assert len(d)==len(rows)
 return d
def score(r):return min(r['mean_logp'],r['min_logp']/4)
def actual_cost(r,pi,po):return r['input']*pi+r['output']*po
def bound0(n):return 1-.05**(1/n) if n else None
def audit(folder,pi,po):
 d=Path(folder);full=load(d/'full.jsonl');names=[];data=[]
 for path in sorted(d.glob('*.jsonl')):
  if path.name=='full.jsonl' or path.name.endswith('.contexts.jsonl'):continue
  rows=load(path)
  if rows:names.append(path.stem);data.append(rows)
 assert data,'No competing methods completed'
 ids=sorted(set(full).intersection(*(set(r) for r in data)),key=lambda k:hashlib.sha256(('lxix-final-'+k).encode()).hexdigest())
 assert len(ids)>=10,'Not enough complete paired rows'
 base=np.array([actual_cost(full[k],pi,po) for k in ids]);ok=np.array([bool(full[k]['em']) for k in ids])
 C=np.array([[actual_cost(r[k],pi,po) for k in ids] for r in data]);Y=np.array([[bool(r[k]['em']) for k in ids] for r in data])
 mincost=np.minimum(base,np.where(~ok|Y,C,np.inf).min(0))
 print(json.dumps(dict(type='retro_oracle_choose_one',n=len(ids),methods=names,baseline_correct=int(ok.sum()),min_cost=float(mincost.sum()),baseline_cost=float(base.sum()),max_saving_zero_loss=float(1-mincost.sum()/base.sum()))))
 n=int(.4*len(ids));cal=np.arange(n);test=np.arange(n,len(ids))
 for name,R,c,y in zip(names,data,C,Y):
  bad=ok&~y;q=np.array([score(R[k]) for k in ids]);oracle=c+bad*base
  print(json.dumps(dict(type='retro_oracle_retry',method=name,n=len(ids),lost=int(bad.sum()),gained=int((~ok&y).sum()),raw_saving=float(1-c.sum()/base.sum()),zero_loss_oracle_retry_saving=float(1-oracle.sum()/base.sum()))))
  for alpha in [.001,.002,.005,.01]:
   values=np.where(bad[cal],q[cal],-np.inf);idx=math.ceil((n+1)*(1-alpha))-1
   cut=np.sort(values)[idx] if idx<n else np.inf
   retry=q[test]<=cut;lost=int((bad[test]&~retry).sum())
   spent=c[test]+retry*base[test]
   # When retrying we return full answer; some short answers originally better will be lost.
   final=np.where(retry,ok[test],y[test])
   print(json.dumps(dict(type='calibrated',method=name,alpha=alpha,n_cal=n,n_test=len(test),threshold=float(cut) if math.isfinite(cut) else str(cut),retry=int(retry.sum()),lost=lost,won=int((~ok[test]&final).sum()),base_correct=int(ok[test].sum()),correct=int(final.sum()),saving=float(1-spent.sum()/base[test].sum()),upper95_zero_loss_marginal=bound0(len(test)) if lost==0 else None)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder');p.add_argument('--input',type=float,default=1);p.add_argument('--output',type=float,default=1);a=p.parse_args();assert a.input>0 and a.output>=0;audit(a.folder,a.input,a.output)
