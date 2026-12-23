import pyarrow.parquet as pq,csv,json
from report import read
a=read('quality');rows={int(v['i']):v for v in a if v['method']=='full'}
d={100*k+j:s for k,b in enumerate(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100)) if 55<=k<=max(rows)//100 for j,s in enumerate(b.to_pylist())}
support={(r['i'],r['method']):r['hit'] for r in read('test')}
with open('disagreements.csv','w') as f:
 w=csv.writer(f);w.writerow('i method question gold full pred delta all_support'.split())
 for r in a:
    i=int(r['i']);v=rows[i];delta=int(r['em'])-int(v['em'])
    if delta:
        row=[i,r['method'],d[i]['question'],r['answer'],v['pred'],r['pred'],delta,support.get((str(i),r['method']),'')]
        w.writerow(row)
        if r['method']=='mix' and delta<0:print(row)
