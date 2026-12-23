import os
os.environ['OMP_NUM_THREADS']='2'
os.environ['OPENBLAS_NUM_THREADS']='2'
from retrieval import *
from controller import Selector
from scipy.stats import binomtest
from pathlib import Path
import math
agent=Selector()
def train():
 rows=pq.read_table('/mnt/data/hp4.parquet').slice(0,4200).to_pylist();X=[];Y=[]
 for i,s in enumerate(rows):
  q,t,d=parts(s);X.append(features(q,t,d)[0]);Y.append(np.isin(t,s['supporting_facts']['title']))
  if i%1000==0:print('training features',i,flush=True)
 g=G(max_iter=135,max_leaf_nodes=15,min_samples_leaf=30,learning_rate=.08,random_state=61,early_stopping=False).fit(np.vstack(X[:3200]),np.concatenate(Y[:3200]))
 mins=np.sort([min(g.predict_proba(x)[:,1][y]) for x,y in zip(X[3200:],Y[3200:])])
 return g,mins[4]
def test(rows,domain,g,cut):
 out=[]
 for i,s in enumerate(rows):
  q,t,d=parts(s);x,bm,lx=features(q,t,d)
  def size(ids):return length(q+'\n'+'\n'.join(d[j] for j in sorted(ids)))
  full=size(range(len(d)));gold=set(s['supporting_facts']['title'])
  t0=time.perf_counter();js,z=agent.select(q,t,d);t_pair=(time.perf_counter()-t0)*1000
  if z is None:z=np.ones(len(d))
  doc=g.predict_proba(x)[:,1]; budget=size(js)
  def choose(score,cap):
   a=[]
   for j in np.argsort(-score):
    if size(a+[int(j)])<=cap:a.append(int(j))
   return a
  choices={'full':list(range(len(d))),'pair_frozen':js,'doc_calibrated':np.where(doc>=cut)[0].tolist()}
  for k,sc in [('bm25',bm),('lx',lx),('doc',doc),('pair',z)]:
   choices[k+'_matched']=choose(sc,budget)
   choices[k+'_half']=choose(sc,full//2)
  for k,a in choices.items():
   out.append([domain,s['id'],k,size(a),full,int(gold<={t[j] for j in a}),len(a),len(gold),t_pair])
  if i%500==0:print(domain,i,flush=True)
 return out
if __name__=='__main__':
 g,cut=train();print('cut',cut,flush=True)
 out=[]
 for dom,p,a,b in [('HotpotQA','/mnt/data/hp4.parquet',6200,7405),('2WikiMultiHopQA','/tmp/wiki.parquet',10576,12576)]:
  rows=pq.read_table(p).slice(a,b-a).to_pylist()
  out+=test(rows,dom,g,cut)
 df=pd.DataFrame(out,columns='domain id method tokens full hit docs ngold pair_ms'.split())
 df.to_csv('results.csv',index=False)
 for dom,r in df.groupby('domain'):
  print(dom)
  for m,a in r.groupby('method'):
   n=len(a);h=a.hit.sum();ci=binomtest(h,n).proportion_ci();print(m,n,h,round(h/n*100,3),round((1-a.tokens.sum()/a.full.sum())*100,3),int(a.tokens.sum()),tuple(round(v*100,2) for v in [ci.low,ci.high]))
  wide=r.pivot(index='id',columns='method',values='hit')
  for m in ['bm25_matched','lx_matched','doc_matched','pair_half','doc_half']:
   v=wide.pair_frozen-wide[m];w=(v==1).sum();l=(v==-1).sum();print('pair frozen vs',m,'wins losses',w,l,'paired p',binomtest(w,w+l).pvalue if w+l else 1)
  print('pair ms median',r[r.method=='full'].pair_ms.median())
