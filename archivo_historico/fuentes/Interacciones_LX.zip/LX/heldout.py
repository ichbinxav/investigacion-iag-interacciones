import pyarrow.parquet as pq,numpy as np,pandas as pd,hashlib,csv,re,time
from rank_bm25 import BM25Okapi
from tokenizers import Tokenizer
tok=Tokenizer.from_file('tokenizer.json').compile()
def length(x):return len(tok.encode(x).ids)
def words(x):return re.findall('[a-z0-9]+',x.lower())
def norm(x):return ' '+' '.join(words(x))+' '
p='../hp4.parquet'
assert hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()=='c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6'
with open('heldout.csv','w') as f:
 out=csv.writer(f);out.writerow('id type method tokens full selected evidence ms'.split())
 for sample in next(pq.ParquetFile(p).iter_batches(batch_size=1300)).to_pylist()[300:]:
    titles=sample['context']['title'];q=sample['question']
    docs=[t+'\n'+''.join(s) for t,s in zip(titles,sample['context']['sentences'])]
    def count(idx):return length(q+'\n'+'\n'.join(docs[i] for i in idx))
    n=len(docs);full=count(range(n))
    sizes=[length(d+'\n')-1 for d in docs]
    for method in ['full','title','bm25','link']:
        t=time.perf_counter()
        if method=='full':chosen=list(range(n))
        else:
            if method=='natural':order=np.arange(n)
            else:
                scores=BM25Okapi([words(x) for x in docs]).get_scores(words(q))
                if method in ('link','title'):
                    titles2=[norm(x.split(' (')[0]) for x in titles];D=list(map(norm,docs))
                    base=scores/max(.01,max(scores))+np.array([1.5*(x in norm(q)) for x in titles2])
                    bonus=np.zeros(n)
                    for i in np.argsort(-base)[:2]:
                        for j in range(n):
                            if i!=j and len(titles2[j])>5 and titles2[j] in D[i]:bonus[j]+=.65*base[i]
                    scores=base+bonus if method=='link' else base
                order=np.argsort(-scores)
            chosen=[];total=length(q)
            for i in order:
                if total+sizes[i]<=full//2:chosen.append(i);total+=sizes[i]
            while chosen and count(chosen)>full//2:chosen.pop()
        size=count(chosen);ms=1000*(time.perf_counter()-t)
        support=set(sample['supporting_facts']['title'])
        ok=support<={titles[i] for i in chosen}
        out.writerow([sample['id'],sample['type'],method,size,full,len(chosen),int(ok),ms])
d=pd.read_csv('heldout.csv')
print(d.groupby('method')[['tokens','full','evidence','ms']].sum())
print(d.groupby(['type','method']).evidence.mean())
