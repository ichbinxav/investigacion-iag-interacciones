import pyarrow.parquet as pq,time,json,itertools
from bert import Bert
from bert32 import Bert as FP
for start,n,model,name,out in [(4200,100,Bert,'deepset','deepset'),(4200,21,Bert,'microsoft','microsoft'),(6200,100,FP,'deepset','pdqa')]:
 b=model(name)
 rows=next(itertools.islice(pq.ParquetFile('../hp4.parquet').iter_batches(batch_size=100),start//100,None)).to_pylist()
 with open(out+'.jsonl','w') as f:
    for i,s in enumerate(rows[:n]):
        d=[x+'\n'+''.join(y) for x,y in zip(s['context']['title'],s['context']['sentences'])]
        t=time.perf_counter();z=b.encode(s['question'],d)
        f.write(json.dumps([start+i,z,time.perf_counter()-t])+'\n')
 del b
