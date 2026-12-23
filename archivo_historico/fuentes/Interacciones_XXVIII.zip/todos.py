import numpy as np,csv
from pathlib import Path
def check(t,k,w=16):
 pos=sum(int(z)<<i for i,z in enumerate(t))
 m=c=0
 for a in range(len(t)-w+1):
  u=((1<<w)-1)<<a
  yes=(pos&u).bit_count()>=k
  b,d=(pos,k) if yes else (~pos,w-k+1)
  while (c&b&u).bit_count()<d:c|=1<<((u&b&~c).bit_length()-1)
  while (m&pos&u).bit_count()<k and (m&~pos&u).bit_count()<=w-k:
   m|=1<<((u&~m).bit_length()-1)
  assert (m&b&u).bit_count()>=d
 assert c.bit_count()<=m.bit_count()
 return m.bit_count(),c.bit_count(),(pos&~m).bit_count()
with open('todos.csv','w') as stream:
 wr=csv.writer(stream);wr.writerow(['base','b','k','reciente','minimo','ocultos'])
 for f in sorted(Path('datos').glob('*.npz')):
  d=np.load(f);s=int(d['split'].item());y=d['y'].astype(int)
  L=(len(y)-s)//128
  for b in np.linspace(0,L-1,min(L,120),dtype=int):
   for k in range(1,17):wr.writerow([f.stem,b,k,*check(y[s+128*b:s+128*b+128],k)])
