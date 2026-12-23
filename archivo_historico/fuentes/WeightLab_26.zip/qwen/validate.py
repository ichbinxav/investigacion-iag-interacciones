import os
from evalmix import *
import struct
rng=np.random.default_rng(26)
out={}
for p in sorted(root.glob('*.w')):
 data=p.read_bytes()
 if p.name=='head.w':data=data[:-7168]
 elif p.stem.startswith('t'):
  off=0;arr=[]
  for k,h in parts.items():
   sh=h['shape'];n=int(np.prod(sh));size=n*2 if len(sh)==1 else n//8192*3056
   if len(sh)>1:arr.append(data[off:off+size])
   off+=size
  assert off==len(data)
  data=b''.join(arr)
 chunks=np.frombuffer(data,'u1').reshape(-1,3056)
 g=((chunks[:,:16,None]>>np.array([0,2,4,6],dtype='u1'))&3).reshape(-1,64)
 for j,c in enumerate([19,36,9]):assert np.all((g==j).sum(1)==c)
 for i in rng.choice(len(chunks),8,replace=False):
  r=chunks[i];a=restore(r.tobytes());values=[];pos=144
  for j,d in enumerate(g[i]):
   b=int(d)+2;s=struct.unpack_from('<e',r,16+2*j)[0];mask=(1<<b)-1
   u=int.from_bytes(r[pos:pos+16*b],'little');pos+=16*b
   values.extend([(((u>>(k*b))&mask)-mask/2)*s for k in range(128)])
  assert pos==3056 and np.array_equal(a,values) and np.isfinite(a).all()
 out[p.name]=[len(chunks),8*8192]
 print(p.name,out[p.name],flush=True)
assert len(out)==30
json.dump(out,open('validation.json','w'))
