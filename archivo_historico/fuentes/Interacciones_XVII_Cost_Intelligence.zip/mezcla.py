"""Mixture of transfer models: update which historic reaction family is relevant."""
exec(open('cartera.py').read().split('rows=[]')[0])
from scipy.special import logsumexp
def mix(trgroups,tg,gamma,noise,method,runfee=100):
 ps=[posterior((g,),tg,gamma,noise) for g in trgroups]
 t=ps[0][0];mus=np.stack([m for t,m,c in ps]);cov=np.stack([c for t,m,c in ps]);v=y[t];s=stock[t];used=np.zeros(len(t),bool);inv=np.zeros(s.shape[1],bool);money=0;best=0
 w=np.ones(len(ps))/len(ps)
 for step in range(len(t)):
  c=runfee+s[:,~inv].sum(1);sd=np.sqrt(np.clip(np.diagonal(cov,axis1=1,axis2=2)+noise,1e-8,None))
  z=(mus-70)/sd;p=w@ndtr(z)
  if method=='media':score=w@mus
  elif method=='prob_cost':score=p/c
  elif method=='EI_cost':score=(w@(sd*(z*ndtr(z)+np.exp(-z*z/2)/np.sqrt(2*np.pi))))/c
  else:score=(w@mus)+1.5*np.sqrt(np.maximum(0,w@(sd*sd+mus*mus)-(w@mus)**2))
  score[used]=-np.inf;i=int(score.argmax());used[i]=1;money+=c[i];inv|=s[i]>0;best=max(best,v[i])
  if best>=70:break
  k=cov[:,:,i].copy();den=cov[:,i,i]+noise;err=v[i]-mus[:,i]
  l=np.log(np.maximum(w,1e-300))-.5*(np.log(den)+err**2/den)
  w=np.exp(l-logsumexp(l))
  # small floor to avoid premature exclusion under domain shift
  w=.98*w+.02/len(w)
  mus+=k*err[:,None]/den[:,None];cov-=k[:,:,None]*k[:,None,:]/den[:,None,None]
 return money+250+2*(step+1),step+1,best,s.max(0).sum()+runfee*len(t)
rows=[]
for fee in [25,100,250]:
 for test in G:
  dev=[g for g in G if g!=test]; candidates=[]
  for gamma,noise in params:
   for method in ['media','prob_cost','UCB','EI_cost']:
    val=[mix([g for g in dev if g!=cal],cal,gamma,noise,method,fee) for cal in dev]
    score=sum(v[0] for v in val)/sum(v[3] for v in val)
    candidates.append((score,gamma,noise,method))
  val,gamma,noise,method=min(candidates)
  cost,k,best,base=mix(dev,test,gamma,noise,method,fee)
  rows.append([fee,test,gamma,noise,method,val,k,best,cost,base,1-cost/base])
r=pd.DataFrame(rows,columns='tarifa grupo gamma noise politica ratio_validacion pruebas mejor coste_CHF exhaustivo_CHF ahorro'.split());r.to_csv('mezcla.csv',index=False)
print(r.to_string(index=False))
print(r.groupby('tarifa').apply(lambda d:pd.Series({'coste':d.coste_CHF.sum(),'base':d.exhaustivo_CHF.sum(),'ahorro':1-d.coste_CHF.sum()/d.exhaustivo_CHF.sum()}),include_groups=False))
