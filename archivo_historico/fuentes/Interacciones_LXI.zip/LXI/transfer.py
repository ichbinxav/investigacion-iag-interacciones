from controller import Selector
from retrieval import parts,length,pq,pd
rows=next(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=300)).to_pylist()
a=Selector();out=[]
for s in rows:
 q,t,d=parts(s); js,z=a.select(q,t,d);gold=set(s['supporting_facts']['title'])
 def size(ix):return length(q+'\n'+'\n'.join(d[l] for l in ix))
 out.append([s['id'],size(range(len(d))),size(js),int(gold<={t[i] for i in js}),int(z is None),len(gold),len(js)])
df=pd.DataFrame(out,columns='id full used hit fallback ngold nsel'.split());df.to_csv('transfer.csv',index=False);print(df.iloc[:,1:].sum());print(df.groupby('ngold').hit.agg(['sum','count']))
