from body16 import *
from rates16 import n,rate
from pathlib import Path
assert n==7615616512
ref=np.load('reference15.npz')
assert np.array_equal(ref['ids'][-6:],ids[-6:])
def grams(z):return set(tuple(r[i:i+8]) for r in z for i in range(len(r)-7))
print('Shared 8-grams test vs calibration+development',len(grams(ids[-6:]) & grams(ids[:-6])))
def audit(w,b):
 y=quant(w,b);z=y.reshape(-1,128);L=1<<b
 m=np.abs(z).max(1);ok=np.zeros(len(z),bool);sc=np.zeros(len(z),'f2');codes=np.zeros_like(z,'u1')
 for p in (0,.5):
  for j in np.arange(1-p,L/2+.01,1):
   a=(m/j).astype('f2').astype('f')
   q=np.rint(z/np.where(a==0,1,a)[:,None]-p)+p
   hit=((q*a[:,None]==z)&(q>=-L/2+p)&(q<=L/2-1+p)).all(1)&~ok
   sc[hit]=a[hit] if p else -a[hit];codes[hit]=(q[hit]+L/2-p).astype('u1');ok|=hit
 assert ok.all(),sum(~ok)
 buf=sc.tobytes()+np.packbits((codes.ravel()[:,None]>>np.arange(b))&1,bitorder='little',axis=None).tobytes()
 assert len(buf)*8==z.size*b+16*len(z)
 scale=np.frombuffer(buf,'<f2',len(z)).astype('f')
 q=(np.unpackbits(np.frombuffer(buf,'u1',offset=2*len(z)),bitorder='little').reshape(-1,b)@(1<<np.arange(b))).reshape(z.shape)
 decoded=(q-L/2+np.where(np.signbit(scale),0,.5)[:,None])*np.abs(scale[:,None])
 assert np.array_equal(decoded,z)
 print('roundtrip',b,z.size,len(buf))
W=bf(np.memmap('E0','<u2','r',shape=(64,D)))
for b in (2,3,4):audit(W,b)
if Path('scores16.npz').exists():
 z=np.load('scores16.npz');assert np.array_equal(z['ids'],ids)
 r=json.load(open('results16.json'));sizes=json.load(open('bits.json'))
 old=ref['loss'][0].mean()
 print('GPTQ',np.exp(old))
 best=min([k for k in r if k not in ('bf16','constant','q4')],key=lambda k:r[k]['devKL'])
 print('dev winner',best)
 vals=np.arange(6)
 for i,k in enumerate(z['names']):
  l=z['loss'][z['choice'][i],i,48:].reshape(6,24).mean(1)
  print(k,sizes[k],r[k]['ppl'],'delta GPTQ %',np.expm1(l.mean()-old)*100,'delta Q4 %',np.expm1(l.mean()-np.log(r['q4']['ppl']))*100,'wins vs GPTQ',sum(l<ref['loss'][0].reshape(6,24).mean(1)))
