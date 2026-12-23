from controller import Selector
from select62 import *
a=Selector();mins=[]
with open('frozen.csv','w') as f:
 w=csv.writer(f);w.writerow('i method tokens hit n'.split())
 for k,b in enumerate(pq.ParquetFile('/tmp/wiki.parquet').iter_batches(batch_size=100)):
    if k>=75:break
    if k<25 or 40<=k<55:continue
    for j,s in enumerate(b.to_pylist()):
        q,t,d=parts(s);ix,z=a.select(q,t,d);gold=set(s['supporting_facts']['title'])
        if k<40:
            mins.append(1 if z is None else min(z[np.isin(t,list(gold))]));continue
        cut=sorted(mins)[6]
        for m,use in [('frozen',ix),('threshold',ix if z is None else choose(z,t,cut))]:
            w.writerow([100*k+j,m,length(prompt(q,d,use)),int(gold<={t[l] for l in use}),len(gold)])
    print(k,flush=True)
print('threshold',cut)
