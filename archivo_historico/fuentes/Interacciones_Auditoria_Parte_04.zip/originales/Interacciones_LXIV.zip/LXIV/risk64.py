"""Finite sample risk audit: saved model outputs only. No inference/network."""
import math,json
import numpy as np,pandas as pd
from scipy.stats import beta
from pathlib import Path
src=Path('/workspace/scratch/ac27a1b3dbc3/recuperacion_LXIII')
def upper(k,n,delta=.05):
 return 1. if k==n else float(beta.ppf(1-delta,k+1,n-k))
def report():
 p=pd.read_csv(src/'paired.csv');f=p.EM0.astype(bool);s=p.EM1.astype(bool);bad=f&~s
 print('FLAN historical',len(p),'lost',bad.sum(),'full input',p.tokens0.sum(),'small',p.tokens1.sum())
 print('oracle pre-gate input',np.where(bad,p.tokens0,p.tokens1).sum(),'saving',1-np.where(bad,p.tokens0,p.tokens1).sum()/p.tokens0.sum())
 print('oracle post-gate input',p.tokens1.sum()+p.tokens0[bad].sum(),'saving',1-(p.tokens1.sum()+p.tokens0[bad].sum())/p.tokens0.sum())
 print('zero events sample minimum for risk targets, one-sided 95%')
 for a in [.05,.02,.01,.001,.0001]:print(a,math.ceil(math.log(.05)/math.log1p(-a)))
 d=pd.read_csv(src/'sentiment_individual.csv');cal=d.iloc[:400];test=d.iloc[400:];N=len(cal)
 # fixed threshold family, margins independent of full, Bonferroni across fixed candidate policies.
 thresholds=[0,.25,.5,.75,1,1.5,2,3,4,5,6,8,float('inf')]
 rows=[]
 for t in thresholds:
  def measure(x):
   retry=np.abs(x.short_margin)<=t
   out=np.where(retry,x.full,x.short)
   bad=(x.full==x.gold)&(out!=x.gold)
   return int(bad.sum()),int(retry.sum()),int((out==x.gold).sum()),1-(45*len(x)+117*retry.sum())/(117*len(x))
  k,r,c,s=measure(cal);a,b,z,v=measure(test)
  rows.append(dict(threshold=t,cal_loss=k,cal_upper=upper(k,N,.05/len(thresholds)),cal_retry=r,cal_saving=s,test_loss=a,test_retry=b,test_correct=z,test_saving=v))
 df=pd.DataFrame(rows);df.to_csv('risk64.csv',index=False)
 print(df.to_string(index=False))
 for risk in [.001,.01,.02,.03,.05]:
  a=df[df.cal_upper<=risk]
  print('target',risk,'chosen',a.sort_values('cal_saving',ascending=False).head(1).to_dict('records'))
if __name__=='__main__':report()
