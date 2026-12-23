from hybrid import *
import numpy as np,csv,bz2
from pathlib import Path
rng=Random(941)
def bench(tag,rows,spatial=False):
    totals=np.zeros((4,3),dtype=int)
    mode=(16,1)
    for row in rows:
        for i in range(0,len(row),128):
            x=row[i:i+128]
            for u,flips in enumerate([set(),{0,1},set(rng.sample(range(3*((len(x)+15)//16)),2)),set(rng.sample(range(len(x)),2))]):
                totals[u]+=[measure(x,mode,None,2,flips)[0],hybrid(x,mode,flips),repeat(x,mode,None,2,flips)]
    for label,t in zip(['clean','burst','early','window'],totals):writer.writerow([tag,label,*t])
    f.flush()
with open('experiment.csv','w') as f:
    writer=csv.writer(f);writer.writerow(['source','test','xl','hybrid','repeat'])
    for name,v in [('max',6),('stock',2)]:
        data=[float(r[-1]) for r in list(csv.reader(open(name+'.csv')))[1:] if r]
        bench(name,[(abs(np.diff(data))>v).astype(int).tolist()])
    face=np.frombuffer(bz2.decompress(Path('face.dat').read_bytes()),dtype=np.uint8).reshape(768,1024,3).astype(int)
    bench('face',(abs(np.diff(face[:,:,0],axis=1))>30).astype(int).tolist())
