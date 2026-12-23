"""Empirical confidence cascade using disjoint deterministic calibration / evaluation IDs.
Uses already generated responses and charges both calls on fallback.
Does not read evaluation gold while choosing thresholds."""
import argparse,math,json,hashlib
from pathlib import Path
from evaluate import read_lines
def risk_score(r):return min(r['mean_logp'],r['min_logp']/4)
def policy(short,full,keys,threshold):
 rows=[]
 for k in keys:
  a,b=short[k],full[k];retry=risk_score(a)<=threshold
  out=b if retry else a
  rows.append((b['input']+b['output'],a['input']+a['output']+retry*(b['input']+b['output']),int(b['em'] and not out['em']),int(not b['em'] and out['em']),int(out['em']),int(retry)))
 return dict(n=len(rows),baseline=sum(x[0] for x in rows),cost=sum(x[1] for x in rows),lost=sum(x[2] for x in rows),won=sum(x[3] for x in rows),correct=sum(x[4] for x in rows),retry=sum(x[5] for x in rows))
def main():
 p=argparse.ArgumentParser();p.add_argument('folder');p.add_argument('--alpha',type=float,default=.005);a=p.parse_args()
 d=Path(a.folder);f=read_lines(d/'full.jsonl')
 for m in ['A','B','C','D','crossfit']:
  s=read_lines(d/(m+'.jsonl'));keys=sorted(set(f)&set(s),key=lambda k:hashlib.sha256(('lxviii-cascade-'+k).encode()).hexdigest())
  if len(keys)<100:continue
  # 40% calibration, 60% evaluation. No threshold fitting on latter.
  n=max(1,int(len(keys)*.4));cal,test=keys[:n],keys[n:]
  bad=[risk_score(s[k]) if f[k]['em'] and not s[k]['em'] else -math.inf for k in cal]
  order=math.ceil((n+1)*(1-a.alpha));cut=sorted(bad)[order-1] if order<=n else math.inf
  # Calibration threshold based on marginal exchangeability for fixed model/score and independent calibration.
  # Historical selector policy and data are not an untouched prospective validation.
  r=policy(s,f,test,cut)
  print(json.dumps(dict(method=m,alpha=a.alpha,calibration=n,threshold=cut,saving=1-r['cost']/r['baseline'],**r),allow_nan=True))
if __name__=='__main__':main()
