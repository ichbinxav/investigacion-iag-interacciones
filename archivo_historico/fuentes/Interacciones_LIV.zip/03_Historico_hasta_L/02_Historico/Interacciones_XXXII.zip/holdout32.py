import numpy as np,matplotlib,gzip,csv
from pathlib import Path
from engine import Oracle,recover,simulated
from experiment import plans
from audit32 import choose_or
from controller32 import ResidualController
from residual import real_read
p=Path(matplotlib.get_data_path())/'sample_data'/'s1045.ima.gz'
a=np.frombuffer(gzip.open(p,'rb').read(),dtype=np.uint16).reshape(256,256)
z=(a>=32768).reshape(-1);aux=np.vstack([np.zeros((1,256)),a[:-1]]).reshape(-1)
c=ResidualController();s=np.zeros(27)
with open('holdout32.csv','w') as stream:
 w=csv.writer(stream);w.writerow(['b','pos','binary','weighted','residual_verified','residual_unverified'])
 for i in range(len(z)//128):
  x=aux[i*128:(i+1)*128];y=sum(int(v)<<j for j,v in enumerate(z[i*128:(i+1)*128]))
  pp=plans(x);j=min(range(27),key=lambda j:(s[j],j!=14,j));O=Oracle(simulated(y));out=choose_or(O,pp[j]);assert out==y
  for k,p in enumerate(pp):
   R=Oracle(simulated(out));assert choose_or(R,p)==out;s[k]+=R.calls
  W=Oracle(simulated(y));assert recover(W,np.argsort(x,kind='stable').tolist(),'moment6')==y
  out,m=c.acquire(x,real_read(y),real_read(y));assert out==y
  w.writerow([i,y.bit_count(),O.calls,W.calls,m['calls'],m['calls']-1])
print('done')
