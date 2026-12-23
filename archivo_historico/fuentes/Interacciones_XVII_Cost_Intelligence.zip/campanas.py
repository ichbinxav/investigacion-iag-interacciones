"""Offline sequential replay, catalog CHF, no physical experiments."""
import numpy as np,pandas as pd
from scipy.special import ndtr
from scipy.linalg import cho_factor,cho_solve
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import rbf_kernel
a=pd.read_csv('data/baumgartner2019_reaction_data.csv')
p=pd.read_csv('data/baumgartner2019_compound_info.csv').set_index('name')['price (CHF)'].to_dict()
# reagent packages, excluding common aryl triflate, stock common materials included in assumed run fee
cat=['Precatalyst','N-H nucleophile ','Base','Make-Up Solvent ID']
names=sorted(set(a[cat].values.ravel())); assert set(names)<=p.keys()
stock=np.asarray([[p[n] if n in r else 0 for n in names] for r in a[cat].values])
# identical price aliases refer to same item
for alt,base in [('tBuBrettPhos (Preliminary)','tBuBrettPhos'),('Triethylamine','TEA')]:
 if alt in names and base in names:
  stock[:,names.index(base)]=np.maximum(stock[:,names.index(base)],stock[:,names.index(alt)])
  stock[:,names.index(alt)]=0
num=['N-H nucleophile concentration (M)','N-H nucleophile equivalents','Aryl triflate concentration (M)','Precatalyst loading in mol%','Base concentration (M)','Base equivalents','Temperature (degC)']
X=np.column_stack([pd.get_dummies(a[cat]).astype(float),StandardScaler().fit_transform(a[num])]);y=a['Reaction Yield'].values
groups=a[cat[1]].values
# fixed settings specified before replay; use recipe features only
K=900*rbf_kernel(X,gamma=0.08)
methods=['aleatorio','barato','media_GP','UCB_GP','EI_GP','EI_por_coste','prob_por_coste','XVII_dos_pasos']
rows=[]
for g in np.unique(groups):
 t=np.flatnonzero(groups==g);tr=np.flatnonzero(groups!=g);n=len(t)
 assert y[t].max()>=70
 A=K[np.ix_(tr,tr)]+100*np.eye(len(tr));B=K[np.ix_(t,tr)]
 ch=cho_factor(A);mu0=40+B@cho_solve(ch,y[tr]-40);cov0=K[np.ix_(t,t)]-B@cho_solve(ch,B.T)
 s=stock[t];v=y[t]
 for run_fee in [25,100,250]:
  full=s.max(0).sum()+run_fee*n
  for seed in range(12):
   rng=np.random.default_rng(seed+757)
   tie=rng.uniform(0,1e-10,n)
   for method in methods:
    mu=mu0.copy();cov=cov0.copy();used=np.zeros(n,bool);inv=np.zeros(s.shape[1],bool);money=0;best=0
    for step in range(n):
     c=run_fee+s[:,~inv].sum(1)
     sd=np.sqrt(np.clip(cov.diagonal()+100,1e-9,None));z=(mu-70)/sd;prob=ndtr(z)
     q=np.clip((mu-max(best,70))/sd,-40,40);ei=sd*(q*ndtr(q)+np.exp(-q*q/2)/np.sqrt(2*np.pi))
     if method=='aleatorio':score=rng.random(n)
     elif method=='barato':score=-c
     elif method=='media_GP':score=mu
     elif method=='UCB_GP':score=mu+1.5*sd
     elif method=='EI_GP':score=ei
     elif method=='EI_por_coste':score=ei/c
     elif method=='prob_por_coste':score=prob/c
     else:
      # Expected probability of a hit within at most two attempts / expected cost.
      # Independence approximation for planning; exact posterior update after measurement.
      # Shared purchases only paid once.
      rem=s[:,~inv];shared=(rem>0).astype(float)@rem.T
      nextc=c[None,:]-shared
      rate=(prob[:,None]+(1-prob[:,None])*prob[None,:])/(c[:,None]+(1-prob[:,None])*nextc)
      rate[used,:]=-np.inf;rate[:,used]=-np.inf;np.fill_diagonal(rate,-np.inf)
      score=np.maximum(prob/c,rate.max(1))
     score[used]=-np.inf;i=np.argmax(score+tie)
     used[i]=True;money+=c[i];inv|=s[i]>0;best=max(best,v[i])
     # actual queried yield only
     if best>=70:break
     k=cov[:,i].copy();den=cov[i,i]+100
     mu+=k*(v[i]-mu[i])/den;cov-=np.outer(k,k)/den
    net=money+250+2*(step+1) if method not in ['aleatorio','barato'] else money
    rows.append([g,run_fee,seed,method,n,step+1,best,money,full,net,1-net/full])
r=pd.DataFrame(rows,columns='grupo tarifa seed metodo universo pruebas rendimiento coste_CHF exhaustivo_CHF neto_CHF ahorro'.split());r.to_csv('campanas.csv',index=False)
print(r.groupby(['tarifa','metodo']).agg(pruebas=('pruebas','mean'),coste=('coste_CHF','mean'),neto=('neto_CHF','mean'),ahorro=('ahorro','mean')).round(3).to_string())
print(r[(r.tarifa==100)&(r.metodo=='XVII_dos_pasos')].groupby('grupo').agg(cost=('neto_CHF','mean'),base=('exhaustivo_CHF','mean'),ahorro=('ahorro','mean')))
