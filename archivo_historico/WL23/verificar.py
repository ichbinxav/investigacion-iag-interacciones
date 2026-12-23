import numpy as np,struct,math,json
from pathlib import Path
from codec import decode
exec(open('compact.py').read().split('W0=W')[0])
for method in ['joint0.5','independent']:
 f=Path(method+'.bin');assert f.stat().st_size==1146512
 with f.open('rb') as h:
  assert struct.unpack('<4sIII',h.read(16))==(b'WL23',1024,3584,64)
  sc=np.exp2(((np.unpackbits(np.frombuffer(h.read(2688),'u1')).reshape(-1,6)@(1<<np.arange(5,-1,-1)))-32).astype('f')/16)
  preds=[]
  for _ in range(16):
   m=np.zeros((64,28),bool)
   for i in range(64):
    x=int.from_bytes(h.read(3),'little');assert x<math.comb(28,10)
    for k in range(10,0,-1):
     j=max(j for j in range(28) if math.comb(j,k)<=x);m[i,j]=True;x-=math.comb(j,k)
   bias=np.frombuffer(h.read(128),'<f2');z=np.empty((64,28,128),'f')
   for k,b in [(~m,2),(m,3)]:
    w=16*b+2;z[k]=decode(np.frombuffer(h.read(w*k.sum()),'u1').reshape(-1,w),b)
   preds.append(T@(z.reshape(64,D)/sc).T+bias)
  assert not h.read()
  mse=np.mean((np.hstack(preds)-reference)**2);print(method,mse,f.stat().st_size)
  assert abs(mse-next(r['test'] for r in json.load(open('compact.json')) if r['method']==method))<1e-6
