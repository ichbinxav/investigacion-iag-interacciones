import os,json,math,time,re
import numpy as np,pandas as pd,pyarrow.parquet as pq
from sklearn.ensemble import HistGradientBoostingClassifier
from rank_bm25 import BM25Okapi
from retrieval import words,norm,parts
from select62 import length,prompt,calc
from sdk import Core,predict
core=Core()
def get(s):
 q,t,d=parts(s);sent=s['context']['sentences'];qset=set(words(q));title_sets=[set(words(k)) for k in t]
 if len(t)<2 or len(set(t))!=len(t) or not all(sent):return None
 x,p,a,b=calc(q,t,d);v=predict(core.doc,x);w=predict(core.pair,p);z=(np.bincount(a,w,minlength=len(t))+np.bincount(b,w,minlength=len(t)))/sum(w);u=np.sqrt(z*v)
 flat=[(i,j,k) for i,a in enumerate(sent) for j,k in enumerate(a)]
 toks=[words(k) for _,_,k in flat];rank=BM25Okapi(toks).get_scores(words(q));mx=max(.01,max(rank));r=rank/mx
 # dictionary of title references across each sentence, plus position and relative rank.
 gold=set(zip(s['supporting_facts']['title'],s['supporting_facts']['sent_id']))
 if not gold.issubset({(t[i],j) for i,j,k in flat}):return None
 feats=[];lex=[];y=[]
 for l,(i,j,k) in enumerate(flat):
  W=set(toks[l]);over=W&qset;links=sum(len(a)>0 and a<=W for h,a in enumerate(title_sets) if h!=i)
  feats.append([u[i],z[i],v[i],rank[l],r[l],len(over),len(over)/max(1,len(qset)),len(over)/max(1,len(W)),len(W),j,j/max(1,len(sent[i])),len(sent[i]),links,len(W&title_sets[i]),int(j==0),int(j==1),len(k)])
  lex.append(u[i]*(.2+max(0,r[l])));y.append(int((t[i],j) in gold))
 return q,t,d,flat,np.asarray(feats),np.asarray(lex),np.array(y),u
def mkprompt(q,t,flat,ids):
 chosen=set(ids);d=[]
 for i,title in enumerate(t):
  lines=[k for l,(ix,j,k) in enumerate(flat) if ix==i and l in chosen]
  if lines:d.append(title+'\n'+''.join(lines))
 return prompt(q,d,range(len(d)))
def main():
 p=pq.read_table('/tmp/wiki.parquet');X=[];Y=[]
 for i,s in enumerate(p.slice(0,2000).to_pylist()):
  a=get(s)
  if a is not None:X.append(a[4]);Y.append(a[6])
  if i%250==0:print('train',i,flush=True)
 model=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,min_samples_leaf=30,learning_rate=.08,early_stopping=False,random_state=64).fit(np.vstack(X),np.concatenate(Y))
 # no pickle needed for audit, portable sklearn can retrain.
 R={'sentence':[],'lexical':[]}
 for s in p.slice(4000,750).to_pylist():
  a=get(s)
  if a is None:continue
  q,t,d,f,x,l,y,u=a
  for k,v in [('sentence',model.predict_proba(x)[:,1]),('lexical',l)]:R[k].append(float(min(v[y.astype(bool)])))
 h={k:sorted(v)[max(0,math.floor((len(v)+1)*.005)-1)] for k,v in R.items()};print('cuts',h,flush=True)
 with open('sentence_results.csv','w') as f,open('sentence_plans.jsonl','w') as g:
  f.write('i,method,tokens,all_facts,all_docs,sentences\n')
  for i,s in enumerate(p.slice(7500,2000).to_pylist(),7500):
   a=get(s)
   if a is None:
    g.write(json.dumps([i,None])+'\n')
    continue
   q,t,d,flat,x,l,y,u=a;hits=set(np.flatnonzero(y));gd={flat[j][0] for j in hits}
   sets=dict(full=list(range(len(flat))),lxii=[j for j,(k,_,__) in enumerate(flat) if u[k]>=core.cut or k in np.argsort(-u)[:2]])
   for k,v in [('sentence',model.predict_proba(x)[:,1]),('lexical',l)]:sets[k]=sorted(set(np.flatnonzero(v>=h[k]).tolist()+np.argsort(-v)[:2].tolist()))
   for k,ids in sets.items():f.write(f'{i},{k},{length(mkprompt(q,t,flat,ids))},{int(hits<=set(ids))},{int(gd<={flat[j][0] for j in ids})},{len(ids)}\n')
   g.write(json.dumps([i,sets])+'\n')
   if i%100==0:print('test',i,flush=True);f.flush();g.flush()
 d=pd.read_csv('sentence_results.csv');print(d.groupby('method').sum(numeric_only=True),flush=True)
if __name__=='__main__':main()
