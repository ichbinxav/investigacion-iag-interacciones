"""Frozen LXII selector + independent budget calibration, no gold labels at inference."""
import numpy as np,pandas as pd,pyarrow.parquet as pq,json,time,math
from sdk import Core,predict
from select62 import calc,prompt,length
from retrieval import parts,norm
from scipy.stats import binomtest
core=Core()
# score models calibrated with independent questions; choose cost weighting on tuning only.
BETA=[0,.25,.5,.75,1.]
ALPHA=.005
def scores(s):
 q,t,d=parts(s); x,p,a,b=calc(q,t,d);v=predict(core.doc,x);w=predict(core.pair,p)
 z=(np.bincount(a,w,minlength=len(d))+np.bincount(b,w,minlength=len(d)))/w.sum()
 u=np.sqrt(v*z);c=np.array([max(1,length(a)) for a in d]);g=np.isin(t,s['supporting_facts']['title'])
 valid=len(set(t))==len(t) and len(d)>=2
 def mass(a,rank):
  # all docs retain a positive score, use cumulative preceding score.
  r=np.argsort(-rank,kind='stable');v=np.zeros_like(a);v[r]=np.r_[0,np.cumsum(a[r])[:-1]]/a.sum();return v
 A={'doc':-v,'pair':-z,'mix':-u,'apsdoc':mass(v,v),'apsmix':mass(u,u)}
 for beta in BETA:A['cost'+str(beta)]=mass(u,u/(c/np.median(c))**beta)
 return q,t,d,g,valid,A,u
def collect(rows,offset):
 out=[]
 for i,s in enumerate(rows):
  q,t,d,g,valid,A,u=scores(s)
  risk={k:float(max(a[g])) if valid else -np.inf for k,a in A.items()}
  out.append((q,t,d,g,valid,A,u,risk))
  if i%250==0:print('features',offset+i,flush=True)
 return out
def cuts(rows):
 n=len(rows);k=math.ceil((n+1)*(1-ALPHA))
 return {m:sorted(a[-1][m] for a in rows)[k-1] if k<=n else np.inf for m in rows[0][-1]}
def choice(a,h,k):
 q,t,d,g,valid,A,u,_=a
 if not valid:return list(range(len(d)))
 s=A[k];return sorted(set(np.where(s<=h)[0].tolist()+np.argsort(s,kind='stable')[:2].tolist()))
def total(a,ids):return length(prompt(a[0],a[2],ids))
def fit(rows,cut):
 return min(['cost'+str(b) for b in BETA],key=lambda m:sum(total(a,choice(a,cut[m],m)) for a in rows))
if __name__=='__main__':
 p=pq.read_table('/tmp/wiki.parquet')
 dev=collect(p.slice(4000,750).to_pylist(),4000)
 best=fit(dev,cuts(dev));print('tune',best,flush=True)
 del dev
 cal=collect(p.slice(4750,750).to_pylist(),4750)
 cut=cuts(cal);print('cal',cut,flush=True)
 test=collect(p.slice(10576,2000).to_pylist(),10576)
 out=[]
 for i,a in enumerate(test,10576):
  q,t,d,g,valid,A,u,_=a
  sets={'full':list(range(len(d))), 'LXII_frozen':sorted(set(np.where(u>=core.cut)[0].tolist()+np.argsort(-u)[:2].tolist())) if valid else list(range(len(d)))}
  for k in ['doc','pair','mix','apsdoc','apsmix',best]:sets['new' if k==best else k]=choice(a,cut[k],k)
  for m,j in sets.items():out.append([i,m,total(a,j),int(all(l in j for l in np.where(g)[0])),len(j)])
 d=pd.DataFrame(out,columns=['i','method','tokens','hit','docs']);d.to_csv('budget_results.csv',index=False)
 print(d.groupby('method')[['tokens','hit','docs']].sum())
