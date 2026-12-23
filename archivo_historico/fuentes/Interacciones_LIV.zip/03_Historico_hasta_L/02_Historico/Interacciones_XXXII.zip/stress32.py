import csv,numpy as np
from pathlib import Path
from experiment import blocks
from residual import ResidualOracle,real_read
from engine import recover
# deterministic maximum-two arbitrary faults. Every query is exact on all healthy channels.
def run(y,order,bad,mode):
 calls=[0]*5
 def one(i,ix,kind,ws):
  calls[i]+=1
  z=y
  if i in bad:
   z=y&(y-1) if mode=='blind' else ((1<<128)-1 if mode=='ones' else 0)
  return real_read(z)(ix,kind,ws)
 def decode(reader):
  O=ResidualOracle(reader,0);return recover(O,order,'moment6')
 def check(i,z):
  a=list(range(128));w=[-1 if z>>j&1 else 1 for j in a]
  return z.bit_count()+one(i,a,4,w)==0
 def majority(ix,k,w):
  v=[one(i,ix,k,w) for i in range(5)];return sorted(v)[2]
 try:
  z=decode(lambda ix,k,w:one(0,ix,k,w))
  # A producer + 2 distinct confirmations, otherwise majority fallback
  if check(1,z) and check(2,z):return z,sum(calls)
 except ValueError:pass
 return decode(majority),sum(calls)
from itertools import combinations
with open('stress.csv','w') as stream:
 wr=csv.writer(stream);wr.writerow(['base','b','classes','scenarios','errors','calls','clean','common_loss'])
 for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
  for t,(b,x,y) in enumerate(blocks(f)):
   if t%10:continue
   order=np.argsort(x,kind='stable').tolist();n=err=cost=0
   for bad in combinations(range(5),2):
    for mode in ('blind','ones','zero'):
     z,c=run(y,order,bad,mode);n+=1;err+=(z^y).bit_count();cost+=c;assert z==y
   z,c=run(y,order,[],'blind');assert z==y
   z,_=run(y,order,[0,1,2],'blind')
   wr.writerow([f.stem,b,y.bit_count(),n,err,cost,c,(y&~z).bit_count()])
