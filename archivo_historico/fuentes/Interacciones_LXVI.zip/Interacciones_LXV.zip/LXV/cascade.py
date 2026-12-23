import numpy as np,pandas as pd,json
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold,cross_val_predict
from sklearn.preprocessing import normalize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
X=np.load('x63.npy',mmap_mode='r')
words=json.load(open('words.json'))['words'];y=np.array([v[1] for v in words])
pred={'gold':y};idx=0;cv=StratifiedKFold(5,shuffle=True,random_state=65)
for k,p,w in json.load(open('plan.json')):
 if not w:continue
 a=X[idx+len(p):idx+len(p)+len(w)];idx+=len(p)+len(w);v=normalize(a)*10
 clf=LogisticRegression(C=1,max_iter=500)
 pred[k]=np.r_[cross_val_predict(clf,v[:400],y[:400],cv=cv,method='decision_function'),clf.fit(v[:400],y[:400]).decision_function(v[400:])]
chars=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(2,5)),LogisticRegression(max_iter=500))
pred['chars']=chars.fit([x[0] for x in words[:400]],y[:400]).decision_function([x[0] for x in words])
d=pd.DataFrame(pred);base=(d.full>0)==d.gold
def row(name,ok,cost,retry):
 b=ok[400:];a=base[400:];print(name,int(b.sum()),int((b&~a).sum()),int((~b&a).sum()),cost,round(1-cost/187200,5),retry)
row('full',base,187200,0)
row('chars',(d.chars>0)==d.gold,0,0)
for k,c in [('zero',21),('short',45)]:
 ok=(d[k]>0)==d.gold;row(k,ok,c*1600,0)
 for t,mask in [('loss',base&~ok),('disagree',base!=ok)]:
  tau=max([0]+abs(d[k][:400][mask[:400]]).tolist());retry=abs(d[k])<=tau;cnt=int(retry[400:].sum())
  print(k,t,'cut',tau)
  row(k+t,(ok&~retry)|(base&retry),c*1600+117*cnt,cnt)
  d[k+t]=retry
d.to_csv('cascade.csv',index=False)
