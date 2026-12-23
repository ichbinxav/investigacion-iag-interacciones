"""Nested group validation to choose a cost policy and GP parameters. No test labels used to choose."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
# Reuse original data preparation only
exec(open('campanas.py').read().split("K=900*rbf_kernel")[0])
from scipy.special import ndtr
from functools import lru_cache
params=[(.02,100),(.08,100),(.2,100),(.08,400)]
policies=['media','prob_cost','UCB','EI_cost','barato']
Ks={gamma:900*rbf_kernel(X,gamma=gamma) for gamma,noise in params}
G=sorted(np.unique(groups))
@lru_cache(None)
def posterior(trgroups,tg,gamma,noise):
 t=np.flatnonzero(groups==tg);tr=np.flatnonzero(np.isin(groups,trgroups));K=Ks[gamma]
 A=K[np.ix_(tr,tr)]+noise*np.eye(len(tr));B=K[np.ix_(t,tr)]
 ch=cho_factor(A);mu=40+B@cho_solve(ch,y[tr]-40);cov=K[np.ix_(t,t)]-B@cho_solve(ch,B.T)
 return t,mu,cov
def replay(trgroups,tg,gamma,noise,method,runfee=100):
 t,mu,cov=posterior(tuple(trgroups),tg,gamma,noise);mu=mu.copy();cov=cov.copy();v=y[t];s=stock[t];used=np.zeros(len(t),bool);inv=np.zeros(s.shape[1],bool);money=0;best=0
 for step in range(len(t)):
  c=runfee+s[:,~inv].sum(1);sd=np.sqrt(np.clip(cov.diagonal()+noise,1e-8,None));z=(mu-70)/sd;p=ndtr(z)
  if method=='media':score=mu
  elif method=='prob_cost':score=p/c
  elif method=='UCB':score=mu+1.5*sd
  elif method=='EI_cost':score=sd*(z*p+np.exp(-z*z/2)/np.sqrt(2*np.pi))/c
  else:score=-c
  score[used]=-np.inf;i=int(score.argmax());used[i]=1;money+=c[i];inv|=s[i]>0;best=max(best,v[i])
  if best>=70:break
  k=cov[:,i].copy();den=cov[i,i]+noise;mu+=k*(v[i]-mu[i])/den;cov-=np.outer(k,k)/den
 return money+250+2*(step+1),step+1,best,s.max(0).sum()+runfee*len(t)
rows=[]
for fee in [25,100,250]:
 for test in G:
  dev=[g for g in G if g!=test]; candidates=[]
  for gamma,noise in params:
   for method in policies:
    val=[replay([g for g in dev if g!=cal],cal,gamma,noise,method,fee) for cal in dev]
    score=sum(v[0] for v in val)/sum(v[3] for v in val)
    candidates.append((score,gamma,noise,method))
  val,gamma,noise,method=min(candidates)
  cost,k,best,base=replay(dev,test,gamma,noise,method,fee)
  rows.append([fee,test,gamma,noise,method,val,k,best,cost,base,1-cost/base])
r=pd.DataFrame(rows,columns='tarifa grupo gamma noise politica ratio_validacion pruebas mejor coste_CHF exhaustivo_CHF ahorro'.split());r.to_csv('cartera.csv',index=False)
print(r.to_string(index=False))
print(r.groupby('tarifa').apply(lambda d:pd.Series({'coste':d.coste_CHF.sum(),'base':d.exhaustivo_CHF.sum(),'ahorro':1-d.coste_CHF.sum()/d.exhaustivo_CHF.sum()}),include_groups=False))
