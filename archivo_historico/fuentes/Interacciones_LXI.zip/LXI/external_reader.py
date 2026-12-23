from bert32 import Bert
import pyarrow.parquet as pq,json,time,itertools
rows=next(itertools.islice(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=50),30,None)).to_pylist()
b=Bert('deepset')
import os
start=sum(1 for _ in open('external.jsonl')) if os.path.exists('external.jsonl') else 0
with open('external.jsonl','a') as f:
 for s in rows[start:]:
    d=[x+'\n'+''.join(y) for x,y in zip(s['context']['title'],s['context']['sentences'])]
    t=time.perf_counter();z=b.encode(s['question'],d)
    f.write(json.dumps([s['id'],z,s['answer'],time.perf_counter()-t])+'\n');f.flush()
