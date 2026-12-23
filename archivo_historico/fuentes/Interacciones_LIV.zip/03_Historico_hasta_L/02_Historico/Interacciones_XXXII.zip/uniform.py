import numpy as np,math,csv
from engine import *
from experiment import plans,search
from audit32 import choose_or,gbs,combbits
rng=np.random.default_rng(20261221)
N=820864;K=23654
with open('uniform.csv','w') as f:
 w=csv.writer(f);w.writerow(['rep','N','K','binary','gbs','count','weighted','weighted_bits','block_conditioned_bits'])
 for rep in range(3):
  v=np.zeros(N,dtype=np.uint8);v[rng.choice(N,K,replace=False)]=1
  sc=np.zeros(27);tot=np.zeros(6);pp=plans(np.zeros(128))
  for block in v.reshape(-1,128):
   y=sum(int(x)<<i for i,x in enumerate(block));O=Oracle(simulated(y));j=min(range(27),key=lambda j:(sc[j],j!=14,j));z=choose_or(O,pp[j]);assert z==y
   for k,p in enumerate(pp):
    R=Oracle(simulated(z));assert choose_or(R,p)==z;sc[k]+=R.calls
   G=Oracle(simulated(y));C=Oracle(simulated(y));W=Oracle(simulated(y));assert gbs(G,list(range(128)),K/N)==y # uses known density as prior but not individual count
   assert recover(C,list(range(128)),'count')==y and recover(W,list(range(128)),'moment6')==y
   tot+=np.array([O.calls,G.calls,C.calls,W.calls,W.bits,combbits(128,y.bit_count())])
  w.writerow([rep,N,K,*tot]);f.flush();print(rep,tot,flush=True)
