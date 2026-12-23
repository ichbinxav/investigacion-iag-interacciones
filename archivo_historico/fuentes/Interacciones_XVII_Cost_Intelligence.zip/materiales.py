"""Experimental materials, disjoint composition clusters. Costs illustrative."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,gzip,json,re
from collections import Counter
from rdkit import Chem
from sklearn.cluster import KMeans
from sklearn.ensemble import ExtraTreesClassifier,RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import rbf_kernel
from scipy.special import expit,logit
from scipy.stats import beta
ptable=Chem.GetPeriodicTable()
def fractions(form):
 tok=re.findall(r'[A-Z][a-z]?|[()]|(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?',form)
 assert ''.join(tok)==form,form
 stack=[Counter()];i=0
 while i<len(tok):
  t=tok[i];i+=1
  if t=='(':stack.append(Counter());continue
  if t==')':part=stack.pop()
  else:part=Counter({t:1})
  mul=1
  if i<len(tok) and tok[i][0] in '0123456789.':mul=float(tok[i]);i+=1
  for k,v in part.items():stack[-1][k]+=mul*v
 assert len(stack)==1
 c=stack[0];z=np.zeros(118)
 for k,v in c.items():z[ptable.GetAtomicNumber(k)-1]=v
 return z/z.sum()
rows=[]; screen=[]
for name in ['steels','expt_gap','glass']:
 a=json.load(gzip.open('data/'+name+'.json.gz'))['data']
 x=np.stack([fractions(r[0]) for r in a]);v=np.array([r[1] for r in a])
 if name=='steels':y=v>=1800
 elif name=='expt_gap':y=(v>=1)&(v<=2)
 else:y=v.astype(bool)
 # composition grouping, no labels
 g=KMeans(n_clusters=8,random_state=17,n_init=10).fit_predict(x)
 for j in range(8):
  te=np.flatnonzero(g==j); ca=np.flatnonzero(g==(j+1)%8);tr=np.flatnonzero((g!=j)&(g!=(j+1)%8))
  probs={};sc={}
  for n,m in [('logistica',LogisticRegression(max_iter=500)),('RF',RandomForestClassifier(n_estimators=100,min_samples_leaf=3,n_jobs=2,random_state=17)),('ET',ExtraTreesClassifier(n_estimators=100,min_samples_leaf=3,n_jobs=2,random_state=17))]:
   m.fit(x[tr],y[tr]);probs[n]=m.predict_proba(x[te])[:,1];sc[n]=m.predict_proba(x[ca])[:,1]
  probs['ensemble']=np.mean(list(probs.values()),axis=0);sc['ensemble']=np.mean(list(sc.values()),axis=0)
  for n in probs:
   cut=sc[n][y[ca]].min() if y[ca].any() else -np.inf; ask=probs[n]>=cut-1e-12
   screen.append([name,j,n,len(te),int(y[te].sum()),int(ask.sum()),int((y[te]&~ask).sum())])
  for seed in range(10):
   rng=np.random.default_rng(seed+17);tiebreak=rng.random(len(te))*1e-10
   for n,p in [*probs.items(),('XVII_adapt',probs['ensemble']),('random',rng.random(len(te)))]:
    if n=='XVII_adapt':
     r=logit(np.clip(p,1e-4,1-1e-4));used=np.zeros(len(te),bool)
     for k in range(1,len(te)+1):
      i=int(np.where(used,-np.inf,r+tiebreak).argmax());used[i]=1
      if y[te[i]]:break
      # same update as chemical experiment, radial proximity on compositions
      r-=np.exp(-.04*np.square(x[te]-x[te[i]]).sum(1))*(.5+expit(r[i]))
     yy=y[te]
    else:
     order=np.argsort(-(p+tiebreak));yy=y[te][order]
     k=int(np.flatnonzero(yy)[0]+1) if yy.any() else len(te)
    # $100 per experiment scenario, model overhead $25/campaign + $2/experiment
    cost=k*100+(25+2*k if n!='random' else 0)
    rows.append([name,j,seed,n,len(te),int(y[te].sum()),k,int(yy.any()),cost,100*len(te)])
r=pd.DataFrame(rows,columns='material grupo seed metodo N hits pruebas encontrado coste exhaustivo'.split());r.to_csv('materiales.csv',index=False)
pd.DataFrame(screen,columns='material grupo metodo N P consultas omisiones'.split()).to_csv('materiales_cribado.csv',index=False)
print(r.groupby(['material','metodo']).apply(lambda d:pd.Series({'N':d.N.sum(),'pruebas':d.pruebas.sum(),'ahorro':1-d.coste.sum()/d.exhaustivo.sum(),'exitos':d.encontrado.sum()/10}),include_groups=False).round(4).to_string())
print('screening',pd.read_csv('materiales_cribado.csv').groupby(['material','metodo'])[['N','P','consultas','omisiones']].sum())
