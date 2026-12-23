from sdk import Core
from retrieval import pq,csv,json,time
import numpy as np
agent=Core();out=[]
for k,b in enumerate(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100)):
 if k>=95:break
 if k<75:continue
 for j,s in enumerate(b.to_pylist()):
    t=s['context']['title'];g=set(s['supporting_facts']['title'])
    a=agent.plan(s['question'],t,[''.join(v) for v in s['context']['sentences']],True)
    out.append([k*100+j,a['full'],a['tokens'],int(g<={t[l] for l in a['indices']}),len(g),len(a['extra']),a['mode']])
with open('replay.csv','w') as f:
 w=csv.writer(f);w.writerow('i full tokens hit n extra mode'.split());w.writerows(out)
print(len(out),np.array([a[1:4] for a in out]).sum(0))
