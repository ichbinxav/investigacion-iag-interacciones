from lab import *
import struct
# Standalone packing test. Sign of stored scale selects the zero-containing grid.
def pack(y,b):
 G=64 if b==2 else 128
 z=y.reshape(-1,G);levels=1<<b
 # Recover a valid grid and scale from exact FP32 dequantized vectors
 maxabs=np.max(np.abs(z),axis=1);ok=np.zeros(len(z),bool);sc=np.zeros(len(z),'f2');codes=np.zeros_like(z,dtype='u1')
 for p in (0,.5):
  for m in np.arange(1-p,levels/2+0.01,1):
   a=(maxabs/m).astype('f2').astype('f')
   q=np.rint(z/np.where(a==0,1,a)[:,None]-p)+p
   hit=((q*a[:,None]==z)&(q>=-levels/2+p)&(q<=levels/2-1+p)).all(1)&~ok
   sc[hit]=a[hit] if p else -a[hit]
   codes[hit]=(q[hit]+levels/2-p).astype('u1');ok|=hit
 assert ok.all(),sum(~ok)
 buf=sc.tobytes()+np.packbits((codes.ravel()[:,None]>>np.arange(b))&1,bitorder='little',axis=None).tobytes()
 assert len(buf)*8==z.size*b+16*len(z)
 scale=np.frombuffer(buf,'<f2',len(z)).astype('f')
 q=(np.unpackbits(np.frombuffer(buf,'u1',offset=2*len(z)),bitorder='little').reshape(-1,b)@(1<<np.arange(b))).reshape(z.shape)
 decoded=(q-levels/2+np.where(np.signbit(scale),0,.5)[:,None])*np.abs(scale[:,None])
 assert np.array_equal(decoded,z)
 return len(buf)
k='model.layers.26.mlp.up_proj'
q=read(k+'.qweight');s=read(k+'.scales')
w=np.empty((128,18944),'f');lib.unpack(q.ctypes.data,s.ctypes.data,w.ctypes.data,128,18944)
for j in range(8):
 t=((q[:16]>>(j*4))&15).astype('f')-8
 assert np.array_equal(w[j::8],t*s[0].astype('f'))
for b in (2,3):
 y=quant(w[:8].copy(),b);print('roundtrip',b,y.size,pack(y,b))
