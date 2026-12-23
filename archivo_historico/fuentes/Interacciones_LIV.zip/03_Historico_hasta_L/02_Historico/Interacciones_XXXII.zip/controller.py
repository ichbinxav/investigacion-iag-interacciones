"""Public acquisition controller. No hidden labels accepted by resolve()."""
import numpy as np
from engine import Oracle,simulated,check_signed,indices
from experiment import plans,search
from robust31 import methods,recover3
from bench import cost,tariffs

class Controller:
 def __init__(self,tariff=0,capability='all'):
  if capability not in ('binary','count','all'):raise ValueError('unsupported capability')
  self.tariff=tariffs[tariff];self.allowed={'binary':[0],'count':[0,1,2,3,4,27,30,31,34,35,38,39],'all':list(range(40))}[capability]
  self.score=np.zeros(40);self.bin_score=np.zeros(27);self.pos=np.ones(8);self.total=np.ones(8)*2
 def resolve(self,x,read,verify_read=None,arbitrate_read=None):
  if len(x)!=128:raise ValueError('requires a 128-element block')
  if (verify_read is None)!=(arbitrate_read is None):raise ValueError('supply both verification paths or neither')
  s=np.argsort(x,kind='stable').tolist();rank={i:j//16 for j,i in enumerate(s)};prob=[self.pos[rank[i]]/self.total[rank[i]]for i in range(128)]
  b=min(range(27),key=lambda j:(self.bin_score[j],j!=14,j))
  dec=methods(x,prob,binary_plan=b);j=min(self.allowed,key=lambda j:(self.score[j],j))
  Os=[Oracle(read)]
  if verify_read is None:z=dec(Os[0],j)
  else:
   Os.extend([Oracle(verify_read),Oracle(arbitrate_read)])
   z=recover3(dec,j,Os)
  # Only the reconstructed vector is used to update the policy.
  for k in self.allowed:
   O=Oracle(simulated(z));assert dec(O,k)==z;self.score[k]+=cost(O.stats(),self.tariff)
  if 0 in self.allowed:
   for k,p in enumerate(plans(x)):
    seen=set()
    def probe(q):seen.add(q);return bool(q&z)
    assert search(probe,p)==z;self.bin_score[k]+=len(seen)
  for i in range(128):self.pos[rank[i]]+=int(z>>i&1);self.total[rank[i]]+=1
  return z,{"method":j,"calls":sum(o.calls for o in Os),"bits":sum(o.bits for o in Os),"volume":sum(o.volume for o in Os),"signed_calls":sum(o.types[3] for o in Os)}
if __name__=='__main__':
 from experiment import blocks
 from pathlib import Path
 result=0
 for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
  model=Controller()
  for i,(b,x,y) in enumerate(blocks(f)):
   if i>=10:break
   read=simulated(y)
   z,metrics=model.resolve(x,read,read,read)
   assert y==z
   result+=1
 print('API blocks',result)
