from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from controller import Selector
from sdk import Core
from retrieval import parts,pq
from select62 import prompt,length
import numpy as np,pandas as pd,time,csv
def data(path,start,n):
 return pq.read_table(path).slice(start,n).to_pylist()
if __name__=='__main__':
 sources=['/tmp/wiki.parquet','/mnt/data/hp4.parquet']
 q=[s['question'] for p in sources for s in data(p,0,2000)]
 clf=make_pipeline(TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=2,sublinear_tf=True),LogisticRegression(C=10,max_iter=500))
 clf.fit(q,np.repeat([0,1],2000))
 import json
 a,b=clf.steps[0][1],clf.steps[1][1]
 json.dump(dict(vocab={k:int(i) for k,i in a.vocabulary_.items()},idf=a.idf_.tolist(),coef=b.coef_[0].tolist(),intercept=float(b.intercept_[0])),open('routing.json','w'))
 W=Core();H=Selector()
 with open('routes.csv','w') as f:
  wr=csv.writer(f);wr.writerow('domain i p_hot full wiki hot wiki_ok hot_ok cpu_route cpu_wiki cpu_hot'.split())
  for dom,(start,n) in enumerate([(7500,2000),(6200,1205)]):
   for i,s in enumerate(data(sources[dom],start,n),start):
    question,t,d=parts(s);g=set(s['supporting_facts']['title']);all_=list(range(len(d)))
    def eval(j):return length(prompt(question,d,j)),int(g<={t[l] for l in j})
    t0=time.process_time();ph=clf.predict_proba([question])[0,1];tr=time.process_time()-t0
    t0=time.process_time();j=W.plan(question,t,[''.join(z) for z in s['context']['sentences']],True)['indices'];tw=time.process_time()-t0
    t0=time.process_time();l=H.select(question,t,d)[0] if 2<=len(d)<=10 else all_;th=time.process_time()-t0
    u,v=eval(j);x,y=eval(l);wr.writerow([dom,i,ph,eval(all_)[0],u,x,v,y,tr,tw,th])
    if i%250==0:print(dom,i,flush=True);f.flush()
