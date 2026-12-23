"""Private offline selector. The input must already contain the candidate documents."""
from pairs import pairfeatures,parts
import json,time,numpy as np
from pathlib import Path
from scipy.special import expit
def save(model):
 def tree(t):
    return [[int(v['feature_idx']),float(v['num_threshold']),int(v['left']),int(v['right']),float(v['value']),int(v['is_leaf'])] for v in t.nodes]
 json.dump({'base':float(model._baseline_prediction.item()),'trees':[tree(p[0]) for p in model._predictors]},open('selector.json','w'))
class Selector:
 def __init__(self):
    self.model=json.load(open(Path(__file__).with_name('selector.json')))
 def select(self,question,titles,docs,cut=.009804246387948063):
    if len(docs)<2 or len(set(titles))!=len(titles) or len(titles)!=len(docs) or any(not v.strip() for v in docs):
        return list(range(len(docs))),None
    x,a,b=pairfeatures(question,titles,docs)
    def score(row):
        out=self.model['base']
        for t in self.model['trees']:
            j=0
            while not t[j][5]:
                f,h,l,r,_,_=t[j]
                j=l if row[f]<=h else r
            out+=t[j][4]
        return out
    v=expit([score(row) for row in x.astype('f').astype(float)])
    z=(np.bincount(a,v,minlength=len(docs))+np.bincount(b,v,minlength=len(docs)))/v.sum()
    return np.where(z>=cut)[0].tolist(),z
def net(full,used,usd_per_million,cpu_s,cpu_usd_per_hour,extra=0):
 return (full-used)*usd_per_million/1e6-cpu_s*cpu_usd_per_hour/3600-extra
if __name__=='__main__':
 import pyarrow.parquet as pq,csv
 from retrieval import p
 rows=pq.read_table(p).slice(6200).to_pylist();agent=Selector();elapsed=[]
 with open('controller.csv','w') as f:
    w=csv.writer(f);w.writerow(['i','seconds','matches'])
    for s,line in zip(rows,open('pairs.jsonl')):
        ref=json.loads(line);q,t,d=parts(s);t0=time.perf_counter();js,z=agent.select(q,t,d);elapsed.append(time.perf_counter()-t0)
        w.writerow([ref['i'],elapsed[-1],js==ref['sets']['p995']])
        assert js==ref['sets']['p995']
 print(len(elapsed),sum(elapsed),np.median(elapsed),net(1711692,774661,2,sum(elapsed),1))
