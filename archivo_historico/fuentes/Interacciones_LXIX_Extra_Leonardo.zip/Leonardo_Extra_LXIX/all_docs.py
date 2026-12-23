"""One joint all-document selector, avoiding the gold-doc filtering of older training.
Training 0:2000, calibration 2000:3000 in each corpus; test fixed historical cohort.
No additional out-of-sample cohort is claimed."""
import os,re,gzip,json,csv,math,time
from collections import Counter
import numpy as np,pandas as pd,pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingClassifier as G
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from tokenizers import Tokenizer
tok=Tokenizer.from_file('/mnt/data/Leonardo_LXVIII/q63tok').compile()
def words(x):return re.findall('[a-z0-9]+',x.lower())
def bag(x):return set(words(x))-ENGLISH_STOP_WORDS
def norm(x):return ' '+' '.join(words(x))+' '
def tag(s):return set(words(s))
KEYS='born birth death died country nationality director directed film release released spouse married award occupation producer band genre author father mother brother sister grandmother grandfather city date year where when earlier later older younger first same both place located founded published played album written writer starring singer actor university population river area length height name'.split()
def feats(s):
 q=s['question'];titles=s['context']['title'];body=s['context']['sentences'];qset=bag(q);qall=tag(q);qt=norm(q)
 T=[bag(x) for x in titles];D=[bag(' '.join(ss)) for ss in body];TD=[norm(x.split(' (')[0]) for x in titles];DD=[norm(' '.join(ss)) for ss in body];n=len(T)
 df=Counter(w for d in D for w in d);idf={w:1+math.log((n+1)/(v+1)) for w,v in df.items()}
 def ov(a,b):return sum(idf.get(x,1) for x in a&b)
 def sim(a,b):return len(a&b)/max(1,len(a|b))
 v=np.array([ov(qset,d)/max(1,len(d))**.3 + 2*ov(qset,t)+4*int(tn in qt and len(tn)>3) for d,t,tn in zip(D,T,TD)])
 links=np.array([[float(j!=k and len(TD[k])>3 and TD[k] in DD[j]) for k in range(n)] for j in range(n)])
 vmax=max(v,default=0);top=np.argsort(-v)[:3]
 weighted=links.T@v;weight_out=links@v
 X=[];I=[]
 for j,ss in enumerate(body):
  Q=qset-T[j];doc=D[j]
  docf=[n,len(ss),len(doc),len(T[j]),v[j],vmax-v[j],sum(v>v[j]),int(TD[j] in qt),len(qset&T[j]),ov(qset,T[j]),ov(qset,doc),sim(qset,doc),weighted[j],weight_out[j],sum(links[j]),sum(links[:,j]),sum(weighted>weighted[j]),*[float(j==k) for k in top],*[links[j,k] for k in top],*[links[k,j] for k in top]]
  # Pad for rare <3 documents.
  docf=docf[:17]+(docf[17:]+[0]*9)[:9] if len(top)<3 else docf
  for l,x in enumerate(ss):
   a=bag(x);aa=tag(x);nn=norm(x);prev=bag(ss[l-1]) if l else set()
   rel=[ov(a,D[k]-qset-T[j]) for k in top if k!=j]
   mention=[float(len(TD[k])>3 and TD[k] in nn) for k in range(n) if k!=j]
   X.append(docf+[l,l/max(1,len(ss)-1),len(a),len(aa),len(x),len(qset),ov(a,qset),ov(a,Q),sim(a,qset),sim(a,Q),len(a&T[j]),len(a&prev),ov(prev,Q),max(rel+[0]),sum(rel),sum(mention),sum(w.isdigit() for w in aa),len(re.findall(r"\b(?:18|19|20)\d\d\b",x)),sum(w[0].isupper() for w in x.split() if w),*[int(k in qall)*2+int(k in aa) for k in KEYS]])
   I.append((j,l))
 return np.array(X,dtype='f'),I
def count(s,ix):
 t=s['context']['title'];b=s['context']['sentences'];ix=sorted(ix);txt='\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in ix if a==j) for j in sorted({a for a,l in ix}))
 return len(tok.encode('Answer the question with a short answer.\nQuestion: '+s['question']+'\nContext: '+txt+'\nAnswer:').ids)
out=[]
for d,p,start,n in [('wiki','/tmp/wiki.parquet',7500,2000),('hot','/mnt/data/hp4.parquet',6200,1205)]:
 data=pq.read_table(p);S=data.slice(0,3000).to_pylist()+data.slice(start,n).to_pylist();del data
 X=[];I=[];Y=[]
 for i,s in enumerate(S):
  x,ix=feats(s);g=set(zip(s['supporting_facts']['title'],s['supporting_facts']['sent_id']));t=s['context']['title']
  X.append(x);I.append(ix);Y.append(np.array([(t[a],l) in g for a,l in ix]))
  if i%1000==0:print(d,i,flush=True)
 m=G(max_iter=150,max_leaf_nodes=31,min_samples_leaf=30,learning_rate=.08,early_stopping=False,random_state=6908).fit(np.vstack(X[:2000]),np.concatenate(Y[:2000]))
 P=np.split(m.predict_proba(np.vstack(X[2000:]))[:,1],np.cumsum(list(map(len,X[2000:])))[:-1])
 cuts=sorted(min(v[y],default=1.) for v,y in zip(P[:1000],Y[2000:3000]))
 for k,s in enumerate(S[3000:]):
  t=s['context']['title'];ix=I[3000+k];p=P[1000+k];g=set(zip(s['supporting_facts']['title'],s['supporting_facts']['sent_id']));full=count(s,set(ix))
  for r in [0,1,3,5,10,20,30,50,75,100]:
   choice={z for z,v in zip(ix,p) if v>=cuts[r]}
   if not choice:choice={ix[int(np.argmax(p))]}
   if len(t)!=len(set(t)):choice=set(ix)
   out.append([d,start+k,r,count(s,choice),int(g<={(t[j],l) for j,l in choice}),full,json.dumps(sorted(choice))])
 print('done',d,flush=True)
with gzip.open('alldoc_plans.csv.gz','wt') as f:w=csv.writer(f);w.writerow('domain i rule tokens hit full plan'.split());w.writerows(out)
b=pd.DataFrame(out,columns='domain i rule tokens hit full plan'.split());a=b.groupby('rule')[['tokens','hit','full']].sum();a['saving']=1-a.tokens/a.full;a.to_csv('alldoc_summary.csv');print(a)
