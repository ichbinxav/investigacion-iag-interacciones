import numpy as np,pandas as pd,math,time
from pathlib import Path
from experiment import blocks
from engine import Oracle,simulated,recover
from residual import real_read
from controller32 import ResidualController
# Hwang-inspired splitting with estimated prevalence, not known true K.
def hwang(O,a,p):
 a=list(a);z=0
 while a:
  n=len(a);k=max(1,min(n,round(n*p)))
  h=1 if n<=2*k-2 else 2**max(0,int(math.log2(max(1,(n-k+1)/k))))
  h=min(h,n);q=a[:h]
  if not O.query(q,0):a=a[h:];continue
  while len(q)>1:
   j=len(q)//2
   if O.query(q[:j],0):q=q[:j]
   else:a=a[j:];q=q[j:]
  z|=1<<a[0];a=a[1:]
 return z
rows=[]
for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
 c=ResidualController();pos=1;seen=128
 for b,x,y in blocks(f):
  a=np.argsort(x,kind='stable').tolist();p=pos/seen
  for name in ['Hwang_est','count','moment6','residual']:
   O=Oracle(simulated(y));t=time.perf_counter()
   if name=='Hwang_est':z=hwang(O,a,p)
   elif name=='residual':z,m=c.acquire(x,real_read(y));O.calls=m['calls'];O.bits=m['bits']
   else:z=recover(O,a,name)
   rows.append([f.stem,b,name,O.calls,O.bits,(z^y).bit_count(),time.perf_counter()-t])
  pos+=y.bit_count();seen+=128
 print(f.stem,flush=True)
d=pd.DataFrame(rows,columns=['source','block','method','calls','bits','errors','seconds']);d.to_csv('reproduced.csv',index=False);print(d.groupby('method').sum(numeric_only=True))
