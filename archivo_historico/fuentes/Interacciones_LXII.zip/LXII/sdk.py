"""Private offline prototype. No model calls, no upload. English documents only."""
from pathlib import Path
from select62 import calc,choose,prompt,length
from scipy.special import expit
import numpy as np,json,time
def predict(model,x):
 def score(r):
    y=model['base']
    for tree in model['trees']:
        k=0
        while not tree[k][5]:
            a,b,l,h,_,_=tree[k];k=l if r[a]<=b else h
        y+=tree[k][4]
    return y
 return expit([score(row) for row in x.astype(float)])
class Core:
 def __init__(self):
    cfg=json.loads(Path(__file__).with_name('mix.json').read_text())
    self.cut=cfg['h'][2];self.doc,self.pair=cfg['models']
 def plan(self,question,titles,bodies,approved=False,cap=None):
    if not question.strip() or not titles or len(titles)!=len(bodies):raise ValueError('Check candidates')
    d=[x+'\n'+y for x,y in zip(titles,bodies)]
    all_=list(range(len(d)));ids=all_;initial=[];mode='full'
    if approved and 2<=len(d)<=10 and len(set(titles))==len(d) and all(t.strip() for t in titles+bodies):
        x,p,a,b=calc(question,titles,d)
        v=predict(self.doc,x);w=predict(self.pair,p)
        z=(np.bincount(a,w,minlength=len(d))+np.bincount(b,w,minlength=len(d)))/w.sum()
        u=np.sqrt(v*z);initial=sorted(np.argsort(-u)[:2].tolist())
        ids=choose(u,titles,self.cut);mode='estimated'
    text=prompt(question,d,ids);tokens=length(text)
    if cap is not None and tokens>cap:return dict(mode='review',required=tokens,prompt=None)
    return dict(mode=mode,indices=ids,extra=sorted(set(ids)-set(initial)) if initial else [],prompt=text,tokens=tokens,full=length(prompt(question,d,all_)))
if __name__=='__main__':
 from retrieval import pq
 c=Core()
 assert c.plan('q',['A'],['text'])['mode']=='full'
 assert c.plan('q',['A','A'],['d','e'],True)['mode']=='full'
 assert c.plan('q',['A'],['d'],cap=1)['mode']=='review'
 with open('sets.jsonl') as src,open('sdk.csv','w') as f:
    f.write('i,wall,cpu,hit\n')
    for k,batch in enumerate(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100)):
        if k<55:continue
        if k>=75:break
        for l,s in enumerate(batch.to_pylist()):
            i,ref=json.loads(next(src));assert i==100*k+l
            t=time.perf_counter();cpu=time.process_time()
            r=c.plan(s['question'],s['context']['title'],[''.join(a) for a in s['context']['sentences']],True)
            f.write(f"{i},{time.perf_counter()-t},{time.process_time()-cpu},{int(r['indices']==ref['mix'])}\n")
        f.flush();print(k,flush=True)
