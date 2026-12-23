from fit6 import *
from pack import Writer
def factors(n):
 with np.load(n+'.npz') as f:return f['P'],f['S'],f['Q']
def write(n,t):
 P,S,Q=factors(n);m=Model(70,'v4c');o=Writer(70,'chosen')
 o.add('_order',0,[0],z(np.argsort(m.mapping).astype('<u2').tobytes()))
 for k,arr in m.idx.items():
  if k==K:continue
  for i,sh,off,size in arr:m.file.seek(off);o.add(k,i,sh,m.file.read(size))
 for j,(i,u,a,b,sh) in enumerate(blocks(m)):
  if j==0:
   U=u.copy();o.add('_shared',0,[0],u.tobytes()+P.tobytes()+struct.pack('<f',t))
  assert np.array_equal(U,u)
  o.add(K,i,sh,a.tobytes()+S[j].tobytes()+Q[i:i+len(a)].tobytes()+b)
 o.finish();assert o.n==70426624 and os.stat(o.name).st_size*8/o.n<=2.5
class Chosen(Model):
 def __init__(self):
  super().__init__(70,'chosen');_,_,off,n=self.idx.pop('_shared')[0];self.file.seek(off);b=self.file.read(n)
  self.u=np.frombuffer(b,'<f4',512);self.P=np.frombuffer(b,'<f2',1536,2048).reshape(512,3).astype('f')
  self.t=struct.unpack('<f',b[-4:])[0]
 def stream(self,k):
  if k!=K:yield from super().stream(k);return
  for i,sh,o,n in self.idx[k]:
   self.file.seek(o);b=self.file.read(n);h=sh[0];a=np.frombuffer(b,'<f2',h)
   s=np.frombuffer(b,'<f2',3,2*h).astype('f')
   q=np.frombuffer(b,'i1',3*h,2*h+6).reshape(h,3)
   yield i,restored(self.u,a,b[5*h+6:],sh)+self.t*((q*s)@self.P.T)
