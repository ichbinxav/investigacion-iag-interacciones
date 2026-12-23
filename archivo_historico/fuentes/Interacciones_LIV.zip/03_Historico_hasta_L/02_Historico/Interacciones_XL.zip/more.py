from limit import guard
from xl import *
from core import train
from random import Random
from collections import deque
import numpy as np, csv, math, bz2
from pathlib import Path
rng=Random(40)
def bench(tag,rows,spatial=False):
    ms=[(16,1),(16,16),(1,1),(8,1)]
    mem=[0,.5,.9,.99];c=np.zeros((4,4));meta=np.zeros(4);tot=np.zeros(11,dtype=int)
    for row in rows:
        for i in range(0,len(row),128):
            x=row[i:i+128];k=c.argmin(axis=1);mode=ms[k[meta.argmin()]]
            q,a,y,_=measure(x,mode,None,2)
            z=np.array([measure(y,t,None,2)[0] for t in ms])
            meta=.9*meta+z[k];c=np.array(mem)[:,None]*c+z
            flips=set(rng.sample(range(3*((len(x)+15)//16)),2))
            u=measure(x,mode,None,2,flips)[0];v=repeat(x,mode,None,2,flips)
            tot+=[len(x),q,*z[k],u,v,guard(x,2,flips),3*len(x)+2,3*a]
    writer.writerow([tag,*tot]);f.flush()
with open('more.csv','w') as f:
    writer=csv.writer(f);writer.writerow('name n meta mem0 mem50 mem90 mem99 random repeat guard worst repeat_clean'.split())
    for name,v in [('max',6),('stock',2)]:
        data=[float(r[-1]) for r in list(csv.reader(open(name+'.csv')))[1:] if r]
        bench(name,[(abs(np.diff(data))>v).astype(int).tolist()])
    face=np.frombuffer(bz2.decompress(Path('face.dat').read_bytes()),dtype=np.uint8).reshape(768,1024,3).astype(int)
    bench('face',(abs(np.diff(face[:,:,0],axis=1))>30).astype(int).tolist())
