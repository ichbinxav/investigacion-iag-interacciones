import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd
from scipy.stats import beta
from sklearn.ensemble import ExtraTreesClassifier,RandomForestClassifier,HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.feature_selection import mutual_info_classif
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
def models():
 return {
 'logistica':make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),LogisticRegression(max_iter=500)),
 'RF':make_pipeline(SimpleImputer(strategy='median'),RandomForestClassifier(n_estimators=100,min_samples_leaf=5,n_jobs=2,random_state=17)),
 'ET':make_pipeline(SimpleImputer(strategy='median'),ExtraTreesClassifier(n_estimators=120,min_samples_leaf=5,n_jobs=2,random_state=17)),
 'HGB':HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=15,min_samples_leaf=15,random_state=17)}
out=[]
def upper(k,n,alpha=.05):return beta.ppf(1-alpha,k+1,n-k) if k<n else 1.
def evaluate(n,x,y,tr,ca,te,cheap,over=.02):
 # x columns known or measured before expensive y; no outcomes in feature selection.
 x=np.asarray(x,float);x[~np.isfinite(x)]=np.nan
 y=y.astype(bool);m=int(y[ca].sum())
 # internal validation chooses classifier. independent calibration calibrates frozen scores.
 ti,vi=train_test_split(tr,test_size=.25,stratify=y[tr],random_state=571)
 if len(cheap)==0:
  ix=SimpleImputer(strategy='median',keep_empty_features=True).fit_transform(x[ti])
  v=mutual_info_classif(ix,y[ti],random_state=17)
  cheap=np.argsort(v)[-min(15,x.shape[1]):]
 def threshold(s,truth):return np.min(s[truth]) if truth.any() else -np.inf
 def fit_subset(cols):
  vscore={};sc={}
  for name,mod in models().items():
   mod.fit(x[ti][:,cols],y[ti]);sv=mod.predict_proba(x[vi][:,cols])[:,1]
   vscore[name]=float((sv>=threshold(sv,y[vi])).mean())
   # refit on all train after choosing model type, no access to calibration labels
   mod.fit(x[tr][:,cols],y[tr])
   sc[name]=(mod.predict_proba(x[ca][:,cols])[:,1],mod.predict_proba(x[te][:,cols])[:,1])
  winner=min(vscore,key=vscore.get);return winner,sc
 c1,s1=fit_subset(cheap);c2,s2=fit_subset(np.arange(x.shape[1]))
 def mask(sc,nm):
  a,b=sc[nm]; return b>=threshold(a,y[ca])-1e-12
 N=len(te);P=int(y[te].sum())
 def record(method,ask,aux,cal_bound,nomodel=False):
  np_ = int(ask.sum());fn=int((~ask&y[te]).sum())
  # variable costs normalized by price per label; all requested y assumed correct
  cost=np_+aux; dev=len(tr)+len(ca)
  out.append([n,method,len(tr),len(ca),m,N,P,np_,fn,upper(fn,P) if P else 1,cal_bound,aux,cost,1-cost/N,1-(cost+100*fn)/N,1-(cost+dev)/(N+dev)])
 # fixed threshold on calibration: conditional FNR tolerance under exchangeability
 bnd=1-.05**(1/m) if m else 1.
 for nm in s2:record(nm,mask(s2,nm),N*(over+.05),bnd)
 q1=mask(s1,c1);q2=mask(s2,c2)
 record('XVII_elegido_'+c2,q2,N*(over+.05),bnd)
 # two potentially expensive stages with allocated cost;  union bound for conditional error
 bnd2=min(1.,2*(1-.025**(1/m))) if m else 1.
 record('XVII_cascada_'+c1+'_'+c2,q1&q2,N*over+.05*q1.sum(),bnd2)
 # Guard prevents automatic skipping when sample-size bound is insufficient. Real shift cannot be certified from counts.
 record('XVII_guardia_5pct',q1&q2 if bnd2<=.05 and not n.startswith('quimica') else np.ones(N,bool),N*over+.05*q1.sum() if bnd2<=.05 and not n.startswith('quimica') else 0,bnd2)
 print(n,m,N,P,[(r[1],r[7],r[8],round(r[13],2)) for r in out if r[0]==n],flush=True)

z=np.load('data/quimica.npz');x,y,s=z['x'],z['y'],z['source']
# freeze by company/source. Train excludes both independent validation sources; Roche as calibration.
tr=np.flatnonzero(~np.isin(s,['JNJ HTE 2024','Merck 2025','Roche 2023']))
ca=np.flatnonzero(s=='Roche 2023')
for g in ['Merck 2025','JNJ HTE 2024']:
 evaluate('quimica_'+g,x,y,tr,ca,np.flatnonzero(s==g),np.r_[0:260,390:520])
for n,cheap in [('semicon',[]),('agua',[0,2,8,9,14,15,20]),('hormigon',[0,3,7])]:
 z=np.load('data/'+n+'.npz');x,y=z['x'],z['y'];N=len(y)
 if n=='hormigon':
  # older data from V. test aged >= 56, train/cal ages <56.
  i=np.flatnonzero(z['age']<56);tr,ca=train_test_split(i,test_size=.35,random_state=17,stratify=y[i]);te=np.flatnonzero(z['age']>=56)
 else:
  tr=np.arange(int(N*.4));ca=np.arange(int(N*.4),int(N*.65));te=np.arange(int(N*.65),N)
 evaluate(n,x,y,tr,ca,te,cheap)
pd.DataFrame(out,columns='sector metodo train cal positivos_cal N P consultas omisiones fn_upper95 cal_bound95 coste_aux coste_variable ahorro_variable ahorro_penalidad100 ahorro_con_previo'.split()).to_csv('cribado.csv',index=False)
