import numpy as np,pandas as pd,json
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold,cross_val_predict
from sklearn.preprocessing import normalize
X=np.load('x63.npy',mmap_mode='r')
Y=np.array([v[1] for v in json.load(open('words.json'))['words']])
V={};i=0
for k,p,w in json.load(open('plan.json')):
 if w:V[k]=normalize(X[i+len(p):i+len(p)+len(w)])*10
 i+=len(p)+len(w)
rng=np.random.default_rng(6502);rows=[]
for r in range(20):
 j=rng.permutation(len(Y));y=Y[j];m={}
 for k,t in V.items():
  v=t[j];clf=LogisticRegression(C=1,max_iter=500)
  m[k]=np.r_[cross_val_predict(clf,v[:400],y[:400],cv=StratifiedKFold(5,shuffle=True,random_state=65),method='decision_function'),clf.fit(v[:400],y[:400]).decision_function(v[400:])]
 base=(m['full']>0)==y
 def tau(k):
  bad=base&((m[k]>0)!=y)
  return max([0]+abs(m[k][:400][bad[:400]]).tolist())
 for mult in [1,1.1,1.2,1.3]:
  a=abs(m['zero'])<=tau('zero')*mult;b=a&(abs(m['short'])<=tau('short')*mult)
  ok=(np.where(b,m['full'],np.where(a,m['short'],m['zero']))>0)==y
  cost=33600+45*a[400:].sum()+117*b[400:].sum()
  rows.append([r,mult,base[400:].sum(),ok[400:].sum(),(base&~ok)[400:].sum(),(~base&ok)[400:].sum(),1-cost/187200])
 print(r,flush=True)
d=pd.DataFrame(rows,columns='seed multiplier baseline correct lost won saving'.split());d['pass']=(d.lost==0)&(d.saving>.5);d.to_csv('repeat.csv',index=False)
print(d.groupby('multiplier').agg({'baseline':'mean','correct':'mean','lost':['mean','min','max'],'saving':['mean','min','max'],'pass':'sum'}).to_string())
