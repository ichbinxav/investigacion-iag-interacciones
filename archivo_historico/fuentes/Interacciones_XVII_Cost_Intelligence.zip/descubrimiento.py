"""External-source screening to first hit. All unsuccessful campaigns included."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import rbf_kernel
from scipy.special import expit,logit
z=np.load('data/quimica.npz');x,y,s=z['x'],z['y'],z['source']
a=pd.read_csv('data/chem.csv',usecols=['Source','Aryl SMILES','Amine SMILES'])
train=np.flatnonzero(~np.isin(s,['JNJ HTE 2024','Merck 2025','Roche 2023']))
te=np.flatnonzero(s=='JNJ HTE 2024')
p1=LogisticRegression(max_iter=500).fit(x[train],y[train]).predict_proba(x[te])[:,1]
p2=ExtraTreesClassifier(n_estimators=100,min_samples_leaf=5,n_jobs=2,random_state=17).fit(x[train],y[train]).predict_proba(x[te])[:,1]
b=a.iloc[te].reset_index(drop=True); yy=y[te];xx=x[te]
res=[]
for j,(g,sub) in enumerate(b.groupby(['Aryl SMILES','Amine SMILES'],dropna=False)):
 idx=sub.index.to_numpy();n=len(idx)
 if n<10:continue
 v=yy[idx];K=rbf_kernel(xx[idx,260:],gamma=.04);p0=(p1[idx]+p2[idx])/2
 for seed in range(5):
  rng=np.random.default_rng(seed+17); noise=rng.random(n)*1e-10
  for method,prior in [('random',rng.random(n)),('logistica',p1[idx]),('ET',p2[idx]),('ensemble',p0),('XVII_adapt',p0)]:
   p=prior.copy();used=np.zeros(n,bool);r=logit(np.clip(p,1e-4,1-1e-4));k=0
   for step in range(n):
    score=np.where(used,-np.inf,p+noise);i=int(score.argmax());used[i]=1
    if v[i]:k=1;break
    if method=='XVII_adapt':
     # decrease neighboring candidates' log odds after negative experiments
     r-=K[:,i]*(.5+expit(r[i]));p=expit(r)
   # same illustrative decision overhead per campaign & tested experiment for model methods
   cost=50*(step+1)+(10+1*(step+1) if method!='random' else 0)
   res.append([j,seed,method,n,int(v.sum()),step+1,k,cost,50*n])
r=pd.DataFrame(res,columns='grupo seed metodo N hits pruebas encontrado coste_USD exhaustivo_USD'.split());r.to_csv('descubrimiento.csv',index=False)
for title,d in [('todos',r),('con_hit',r[r.hits>0])]:
 print(title,d.groupby('metodo').apply(lambda d:pd.Series({'grupos':d.grupo.nunique(),'consultas':d.pruebas.sum(),'ahorro':1-d.coste_USD.sum()/d.exhaustivo_USD.sum(),'fraccion_exitos':d.encontrado.mean()}),include_groups=False).to_string())
