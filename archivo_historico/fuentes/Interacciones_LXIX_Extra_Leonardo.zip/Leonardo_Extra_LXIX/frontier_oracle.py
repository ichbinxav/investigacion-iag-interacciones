"""Exact per-question oracle frontier for a finite set of plans. NOT a deployed selector."""
import numpy as np,csv,json
z=np.load('ensemble_scores.npz');C=z['cost'];Y=z['hit'];F=z['full'];C=np.c_[C,F];Y=np.c_[Y,np.ones(len(F),dtype=int)]
lo=C.min(1);hitcost=np.where(Y==1,C,10**9).min(1);delta=hitcost-lo
order=np.argsort(delta,kind='stable')
ks=np.r_[0,np.cumsum(delta[order])];tot=lo.sum()+ks;N=len(F);f=F.sum()
assert np.all(delta>=0)
print('policies',C.shape[1],'minimum arbitrary cost',lo.sum(),'minimum oracle full evidence',hitcost.sum(),'saving',1-hitcost.sum()/f)
with open('oracle_frontier.csv','w') as stream:
 w=csv.writer(stream);w.writerow(['max_missing_evidence','min_cost','max_saving'])
 for k in range(N+1):w.writerow([N-k,int(tot[k]),1-tot[k]/f])
for budget in [.55,.58,.60,.63,.65,.70,.75,.80]:
 n=np.searchsorted(tot,(1-budget)*f,side='right')-1
 print('target',budget,'max hits',n if n>=0 else 'infeasible','minimum losses',N-n if n>=0 else 'infeasible')
# Exact minimum incremental cost of pre-generation oracle for hybrid r5/r10/r20.
# Count disagreements versus B on both questions, not just net successes.
import pandas as pd
a=pd.read_csv('new_plans.csv.gz');a=a[(a.model=='hybrid')&(a.anchor==0)]
b=pd.read_csv('oracle.csv');b=b[b.method=='B'].copy()
b[['domain','i']]=b.id.str.split(':',expand=True);b.i=b.i.astype(int)
for r in [5,10,20]:
 p=a[a.rule==r].merge(b,on=['domain','i'],suffixes=('_new','_B'),validate='one_to_one')
 print('hybrid',r,'gained',sum((p.hit_new==1)&(p.hit_B==0)),'lost',sum((p.hit_new==0)&(p.hit_B==1)))
