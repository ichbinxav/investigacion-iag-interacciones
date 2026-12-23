import csv,numpy as np
from pathlib import Path
from experiment import blocks
from engine import *
with open('bayes.csv','w') as stream:
 wr=csv.writer(stream);wr.writerow(['base','b','pos','method','calls','bits','volume','or','count','weighted'])
 for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
  pos=np.ones(8);total=np.ones(8)*2
  for b,x,y in blocks(f):
   s=np.argsort(x,kind='stable').tolist();rank={i:j//16 for j,i in enumerate(s)};prob=[pos[rank[i]]/total[rank[i]] for i in range(128)]
   O=Oracle(simulated(y));z=recover(O,s,'bayes',128,prob);assert z==y
   wr.writerow([f.stem,b,y.bit_count(),27,*O.stats()])
   for i in range(128):pos[rank[i]]+=int(y>>i&1);total[rank[i]]+=1
  stream.flush();print(f.stem,flush=True)
