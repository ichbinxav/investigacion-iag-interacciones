from pathlib import Path
import numpy as np,pandas as pd,json
from sklearn.preprocessing import normalize
from sklearn.linear_model import LogisticRegression
from scipy.linalg import solve
src=Path('../LXV')
X=np.load(src/'x63.npy',mmap_mode='r')
Y=np.array([v[1] for v in json.load(open(src/'words.json'))['words']])
V={};i=0
for k,p,w in json.load(open(src/'plan.json')):
 if w:V[k]=normalize(X[i+len(p):i+len(p)+len(w)].astype('d'))*10
 i+=len(p)+len(w)
K=V['zero']@V['zero'].T
out=[];ind=[]
for seed,n in [(6502,20),(6602,30)]:
 rng=np.random.default_rng(seed)
 for r in range(n):
  j=rng.permutation(len(Y));y=Y[j];c=slice(300,400);test=slice(400,None)
  def fit(k):
   x=V[k][j];return LogisticRegression(C=1,max_iter=500).fit(x[:300],y[:300]).decision_function(x)
  f=fit('full');z=fit('zero');base=(f>0)==y
  B=K[:,j[:300]][j];mu=f[:300].mean()
  pred=mu+B@solve(B[:300]+np.eye(300),f[:300]-mu,assume_a='pos')
  for name,m in [('direct',z),('ridge',pred)]:
   bad=(m>0)!=(f>0)
   for rule,t in [('raw',-1),('residual',max(abs(m[c]-f[c]))),('disagree',max([0]+abs(m[c][bad[c]]).tolist())),('loss',max([0]+abs(m[c][bad[c]&base[c]]).tolist()))]:
    retry=abs(m)<=t;ans=np.where(retry,f,m)>0;ok=ans==y
    gained=(ok&~base)[test].sum();lost=(base&~ok)[test].sum();nretry=retry[test].sum()
    saving=1-(21*1600+117*nretry)/187200
    out.append([seed,r,name,rule,t,base[test].sum(),ok[test].sum(),gained,lost,nretry,saving,int(saving>.5 and lost==0)])
    if r==0:
     ind.extend(zip([seed]*1600,[name]*1600,[rule]*1600,j[test],y[test],f[test],m[test],retry[test],ans[test]))
  if not r%5:print(seed,r,flush=True)
d=pd.DataFrame(out,columns='seed split model rule threshold base correct gained lost retry saving success'.split());d.to_csv('splits.csv',index=False)
pd.DataFrame(ind,columns='seed model rule id gold full estimate retry answer'.split()).to_csv('rows.csv',index=False)
print(d.groupby(['seed','model','rule']).agg({'base':'mean','correct':'mean','lost':['mean','min','max'],'saving':['mean','min','max'],'success':'sum'}).to_string())
