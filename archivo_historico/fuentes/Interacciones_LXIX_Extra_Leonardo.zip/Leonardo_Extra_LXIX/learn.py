import re,math,csv,json,gzip,time
import numpy as np
from collections import Counter
import pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingClassifier as G
from sklearn.feature_extraction.text import HashingVectorizer,ENGLISH_STOP_WORDS
from sklearn.linear_model import LogisticRegression
from scipy.special import expit
from tokenizers import Tokenizer
from pathlib import Path
src=Path('/mnt/data/Leonardo_LXVIII')
tok=Tokenizer.from_file(str(src/'q63tok')).compile()
prior={s['id']:s['plans']['prior'] for s in map(json.loads,gzip.open(src/'questions.jsonl.gz','rt'))}
def ws(s):return re.findall(r"[a-z0-9]+",s.lower())
def content(s):return set(ws(s))-ENGLISH_STOP_WORDS
def norm(s):return ' '+' '.join(ws(s))+' '
def grams(s,n):w=ws(s);return set(zip(*(w[i:] for i in range(n))))
keys='born birth death died country nationality director directed film release released spouse married award occupation producer band genre author father mother brother sister grandmother grandfather city date year where when earlier later older younger first same both place located founded published played album written writer starring singer actor university population river area length height name'.split()
def encode(q,c):return len(tok.encode('Answer the question with a short answer.\nQuestion: '+q+'\nContext: '+c+'\nAnswer:').ids)
def features(s,ids):
 q=s['question'];titles=s['context']['title'];body=s['context']['sentences'];qset=content(q);qa=set(ws(q));qb=grams(q,2);qc=grams(q,3);qnorm=norm(q)
 dt=[content(t) for t in titles];dn=[norm(t.split(' (')[0]) for t in titles]
 bwords={j:content(' '.join(body[j])) for j in ids}
 allsent=[content(x) for j in ids for x in body[j]]
 df=Counter(u for a in allsent for u in a);N=len(allsent)
 idf={u:1+math.log((N+1)/(v+1)) for u,v in df.items()}
 def overlap(a,b):return sum(idf.get(u,1) for u in a&b)
 def jac(a,b):return len(a&b)/max(1,len(a|b))
 X=[];txt=[];idx=[]
 qrel=[k for k in keys if k in qa]
 for j in ids:
  others=[k for k in ids if k!=j];Q=qset-dt[j];doc=bwords[j];xs=[]
  for l,x in enumerate(body[j]):
   a=content(x);aa=set(ws(x));xx=norm(x);b=grams(x,2);c=grams(x,3)
   cross=[overlap(a,bwords[k]-dt[j]-qset) for k in others]
   titlematch=[len(a&dt[k])/max(1,len(dt[k])) for k in others]
   mention=[int(dn[k] in xx and len(dn[k])>3) for k in others]
   before=content(body[j][l-1]) if l else set()
   after=content(body[j][l+1]) if l+1<len(body[j]) else set()
   upper=[w for w in re.findall(r'[A-Za-z0-9]+',x) if w[0].isupper()]
   num=[u for u in aa if u.isdigit()];shared=qa&aa
   f=[l,l/max(1,len(body[j])-1),len(body[j]),len(a),len(aa),len(x),len(qset),len(ids),
      len(qset&dt[j]),int(dn[j] in qnorm),len(qset&doc),overlap(qset,doc),len(a&qset),overlap(a,qset),jac(a,qset),
      len(a&Q),overlap(a,Q),jac(a,Q),len(a&dt[j]),len(qb&b),len(qc&c),len(shared),len(num),len(upper),len(a&before),len(a&after),
      overlap(Q,before),overlap(Q,after),sum(cross),max(cross+[0]),sum(titlematch),max(titlematch+[0]),sum(mention),
      len(a)/max(1,len(doc)),len(a&qset)/max(1,len(a)),len(a&Q)/max(1,len(Q)),sum(idf.get(u,0) for u in a if df[u]>1),
      int(x.lstrip().startswith(('He ','She ','It ','They ','The '))),len(re.findall(r"\b(?:18|19|20)\d\d\b",x)),
      *[int(k in qa)*2+int(k in aa) for k in keys]]
   xs.append(f);idx.append((j,l))
   # Sparse interactions, not text embeddings: lexical relation cues and shared terms.
   terms=['q_'+u for u in qset]+['s_'+u for u in a]+['shared_'+u for u in a&qset]
   terms+=['rel_'+k+'_'+u for k in qrel for u in sorted(a,key=lambda u:(-idf.get(u,1),u))[:14]]
   terms+=['pos_'+str(min(l,4))+'_'+k for k in qrel]+['pos_'+str(min(l,4))]
   terms+=['type_'+k+'_'+z for k in qrel for z in keys if z in aa]
   txt.append(' '.join(terms))
  # Relative features within each document, including max/sentence rank of lexical and cross signals.
  if xs:
   arr=np.asarray(xs,dtype='f')
   selected=[12,13,16,19,28,30,31,34,35]
   z=arr[:,selected];ranks=np.asarray([np.mean(z<=row,axis=0) for row in z],dtype='f')
   ratios=z/np.maximum(np.max(z,axis=0),1e-6)
   X.extend(np.c_[arr,ranks,ratios])
 return np.asarray(X,dtype='f'),txt,idx
out=[]
for domain,path,start,n in [('wiki','/tmp/wiki.parquet',7500,2000),('hot','/mnt/data/hp4.parquet',6200,1205)]:
 p=pq.read_table(path);S=p.slice(0,3000).to_pylist()+p.slice(start,n).to_pylist();del p
 X=[];T=[];I=[];Y=[]
 for i,s in enumerate(S):
  t=s['context']['title'];g=set(zip(s['supporting_facts']['title'],s['supporting_facts']['sent_id']))
  ids=[j for j,z in enumerate(t) if z in s['supporting_facts']['title']] if i<3000 else sorted(set(j for j,k in prior[domain+':'+str(start+i-3000)]))
  if not ids:ids=list(range(len(t)))
  x,text,ix=features(s,ids);X.append(x);T.append(text);I.append(ix);Y.append(np.asarray([(t[j],l) in g for j,l in ix],dtype=bool))
  if i%1000==0:print(domain,i,flush=True)
 a=np.vstack(X[:2000]);y=np.concatenate(Y[:2000]);print('fit',domain,a.shape,flush=True)
 clf=G(max_iter=200,max_leaf_nodes=15,min_samples_leaf=20,learning_rate=.07,early_stopping=False,random_state=6901).fit(a,y)
 v=HashingVectorizer(n_features=2**17,alternate_sign=False,token_pattern=r'(?u)\b\w+\b',dtype=np.float32)
 z=v.transform([t for ts in T[:2000] for t in ts]);reg=LogisticRegression(C=1.,max_iter=200,solver='liblinear',random_state=6901).fit(z,y)
 raw=clf.decision_function(np.vstack(X[2000:]));sp=reg.decision_function(v.transform([t for ts in T[2000:] for t in ts]))
 split=np.cumsum([len(x) for x in X[2000:]])[:-1]
 scores={'dense':np.split(expit(raw),split),'hybrid':np.split(expit(.8*raw+.2*sp),split)}
 for model,P in scores.items():
  for anchor in [0,1]:
   # anchor=1 keeps first sentence in each candidate doc, anchor=0 permits its removal.
   mins=[]
   for ix,y,pred in zip(I[2000:3000],Y[2000:3000],P[:1000]):
    k=np.array([not anchor or l!=0 for j,l in ix],dtype=bool)&y
    mins.append(min(pred[k],default=1.))
   cuts=sorted(mins)
   for k,s in enumerate(S[3000:]):
    row=start+k;t=s['context']['title'];b=s['context']['sentences'];ix=I[3000+k];p=P[1000+k];g=set(zip(s['supporting_facts']['title'],s['supporting_facts']['sent_id']))
    for r in [-1,0,1,3,5,10,20,30,50,75,100]:
     cut=0 if r<0 else cuts[r];choice=set((j,l) for (j,l),score in zip(ix,p) if (anchor and l==0) or score>=cut)
     if not choice:choice={ix[int(np.argmax(p))]}
     if len(t)!=len(set(t)):choice={(j,l) for j,ss in enumerate(b) for l in range(len(ss))}
     docs=['%s\n%s'%(t[j],''.join(b[j][l] for a,l in sorted(choice) if a==j)) for j in sorted(set(a for a,l in choice))]
     out.append([domain,row,model,anchor,r,cut,encode(s['question'],'\n'.join(docs)),int(g<={(t[j],l) for j,l in choice}),json.dumps(sorted(choice))])
 print('complete',domain,flush=True)
with gzip.open('new_plans.csv.gz','wt') as f:w=csv.writer(f);w.writerow('domain i model anchor rule cut tokens hit plan'.split());w.writerows(out)
import pandas as pd
d=pd.DataFrame(out,columns='domain i model anchor rule cut tokens hit plan'.split())
summary=d.groupby(['model','anchor','rule'])[['tokens','hit']].sum();summary['saving']=1-summary.tokens/3713627
summary.to_csv('selector_summary.csv');print(summary.to_string())
