import numpy as np,json,pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import normalize
from sklearn.neighbors import KNeighborsClassifier
X=np.load('x63.npy',mmap_mode='r');z=np.load('logits.npz')
y=np.array([v[1] for v in json.load(open('words.json'))['words']])
pred={'gold':y};idx=0;weights={}
for k,p,w in json.load(open('plan.json')):
 if not w:continue
 a=X[idx+len(p):idx+len(p)+len(w)];idx+=len(p)+len(w);v=normalize(a)*10
 margin=(z[k][:,0]-z[k][:,1]).reshape(-1,1);pred[k]=(margin[:,0]>0).astype(int)
 for m,model,x in [('vector',LogisticRegression(C=1,max_iter=500),v),('margin',LogisticRegression(C=1,max_iter=500),margin),('neighbor',KNeighborsClassifier(n_neighbors=1),v)]:
  model.fit(x[:400],y[:400]);pred[k+'_'+m]=model.predict(x)
  if m!='neighbor':
   weights[k+'_'+m]=np.r_[model.intercept_,model.coef_[0]]
np.savez('probes.npz',**weights)
df=pd.DataFrame(pred);df.to_csv('probe_predictions.csv',index=False)
def stats(df):
 a=df.iloc[400:];base=a.full==a.gold
 for k in a.columns[1:]:
  c=a[k]==a.gold;print(k,c.sum(),int((~base&c).sum()),int((base&~c).sum()),'invalid',int((a[k]<0).sum()))
stats(df)
