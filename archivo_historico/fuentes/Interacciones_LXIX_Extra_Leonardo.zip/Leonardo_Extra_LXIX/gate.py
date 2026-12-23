"""Exploratory cross-fitted budget policy; candidate plans and targets are frozen."""
import gzip,json,csv,re,math
from collections import Counter
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as G
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from sklearn.model_selection import StratifiedKFold
p='/mnt/data/Leonardo_LXVIII/questions.jsonl.gz'
rows=[json.loads(l) for l in gzip.open(p,'rt')]
M=['full','prior','A','B','C','D','crossfit']
labels={(r['id'],r['method']):(int(r['initial']),int(r['hit'])) for r in csv.DictReader(open('oracle.csv'))}
def words(s):return set(re.findall('[a-z0-9]+',s.lower()))-ENGLISH_STOP_WORDS
keys='who what when where which how country city year director directed film release birth born death died spouse married award author name same both earlier later older younger first second father mother brother sister grandfather grandmother located founded'.split()
X=[];C=[];Y=[]
for s in rows:
 q=words(s['question']);t=s['titles'];b=s['sentences'];titles=[words(x) for x in t];a=[words(' '.join(ss)) for ss in b];n=len(t)
 plan={m:set(map(tuple,s['plans'][m])) for m in M}
 # Use recorded full cost from CSV; replaced below with direct lookup.
 full_context=plan['full'];prior=plan['prior'];F=[]
 for m in M:
  chosen=plan[m];js=sorted({j for j,l in chosen});om=full_context-chosen
  sd={j for j,l in chosen};jprior={j for j,l in prior}
  terms=[words(b[j][l]) for j,l in chosen];missed=[words(b[j][l]) for j,l in prior-chosen]
  union=set().union(*terms) if terms else set()
  miss=set().union(*missed) if missed else set()
  fullwords=set().union(*a)
  perdoc=[sum(1 for j,l in chosen if j==k) for k in js]
  overlap=[len(q&w) for w in terms]
  ptitle=[len(q&titles[j]) for j in js];ntitle=[len(q&titles[j]) for j in range(n) if j not in sd]
  cross=[len(titles[k]&w)/max(1,len(titles[k])) for j,l in chosen for w in [words(b[j][l])] for k in js if k!=j]
  prev=[len(q&words(b[j][l])) for j,l in prior-chosen]
  F.append([int(s['domain']=='hot'),len(q),len(s['question']),n,len(full_context),len(prior),len(chosen),len(js),len(om),len(prior-chosen),len(jprior-sd),len(union),len(miss),
       len(q&union),len(q&miss),len(q&fullwords),len(q-union),len(q&union)/max(1,len(q)),len(q&miss)/max(1,len(q)),
       sum(overlap),max(overlap+[0]),min(overlap+[0]),sum(ptitle),max(ptitle+[0]),max(ntitle+[0]),sum(ntitle),
       min(perdoc+[0]),max(perdoc+[0]),sum(l==0 for j,l in chosen),sum(l==0 for j,l in prior-chosen),max(cross+[0]),sum(cross),sum(v==1 for v in cross),max(prev+[0]),sum(prev),
       *[len(chosen-plan[k]) for k in M],*[len(plan[k]-chosen) for k in M],*[int(m==k) for k in M],*[int(k in q) for k in keys]])
 X.append(F)
# Recorded counts and evidence labels.
full={r['id']:int(r['full']) for r in csv.DictReader(open('oracle.csv'))}
for s in rows:
 C.append([full[s['id']] if m=='full' else labels[s['id'],m][0] for m in M])
 Y.append([0 if m=='full' else 1-labels[s['id'],m][1] for m in M])
X=np.asarray(X,dtype='f');C=np.array(C);Y=np.array(Y);N=len(X)
# Include candidate costs and relative cost.
X=np.concatenate([X,C[:,:,None].astype('f'),(C/C[:,0,None])[:,:,None].astype('f')],axis=2)
folds=list(StratifiedKFold(n_splits=5,shuffle=True,random_state=6902).split(np.arange(N),[s['domain'] for s in rows]))
lambdas=np.r_[0,np.geomspace(10,1e7,100)]
targets=[.55,.58,.60,.61,.62,.63,.64]
out=[]
for k,(_,test) in enumerate(folds):
 cal=folds[(k+1)%5][1];train=np.array(sorted(set(range(N))-set(test)-set(cal)))
 m=G(max_iter=100,max_leaf_nodes=15,min_samples_leaf=40,learning_rate=.05,early_stopping=False,random_state=6902+k).fit(X[train].reshape(-1,X.shape[-1]),Y[train].ravel())
 q=make_pipeline(StandardScaler(),LogisticRegression(C=.25,max_iter=500)).fit(X[train].reshape(-1,X.shape[-1]),Y[train].ravel())
 for policy,P in [('tree',m.predict_proba(X.reshape(-1,X.shape[-1]))[:,1]),('linear',q.predict_proba(X.reshape(-1,X.shape[-1]))[:,1])]:
  P=P.reshape(N,-1);P[:,0]=0
  # all lambda options selected using only calibration labels and costs.
  candidates=[]
  for l in lambdas:
   ix=np.argmin(C+l*P,axis=1);cost=C[np.arange(N),ix];loss=Y[np.arange(N),ix]
   candidates.append((l,ix,cost,loss))
  for target in targets:
   feasible=[z for z in candidates if z[2][cal].sum()<=(1-target)*C[cal,0].sum()]
   l,ix,cost,loss=min(feasible,key=lambda z:(z[3][cal].sum(),z[2][cal].sum())) if feasible else candidates[0]
   for j in test:out.append([rows[j]['id'],policy,k,target,l,M[ix[j]],int(cost[j]),int(loss[j]),int(C[j,0])])
 print('fold',k,flush=True)
with gzip.open('gate.csv.gz','wt') as f:w=csv.writer(f);w.writerow('id model fold target lambda method cost failure full'.split());w.writerows(out)
import pandas as pd
a=pd.DataFrame(out,columns='id model fold target lambda method cost failure full'.split());s=a.groupby(['model','target'])[['cost','failure','full']].sum();s['saving']=1-s.cost/s.full
s.to_csv('gate_summary.csv');print(s)
