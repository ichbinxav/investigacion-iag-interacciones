"""Secondary diagnostic. Hard per-request cap, no marginal conformal claim."""
from retrieval import *
import itertools
out=[]
for k,batch in enumerate(pq.ParquetFile(p).iter_batches(batch_size=100)):
 if k<62:continue
 if k==62:ref=iter(map(json.loads,open('pairs.jsonl')))
 for s in batch.to_pylist():
    u=next(ref);q,t,d=parts(s);g=set(s['supporting_facts']['title'])
    def size(j):return length(q+'\n'+'\n'.join(d[l] for l in j))
    full=size(range(len(d)));budget=full//2
    j=[];current=length(q)
    for i in np.argsort(-np.array(u['scores'])):
        c=length(d[i]+'\n')-1
        if current+c<=budget:j.append(int(i));current+=c
    while j and size(j)>budget:j.pop()
    out.append([u['i'],full,size(j),int(g<={t[i] for i in j}),str(j)])
df=pd.DataFrame(out,columns='i full used hit selected'.split());df.to_csv('hard.csv',index=False)
assert len(df)==1205 and (df.used<=df.full//2).all()
print(df[['full','used','hit']].sum())
