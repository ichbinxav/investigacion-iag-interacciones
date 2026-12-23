from pack import *
K='embed_out.weight'
def repack():
 m=Model(70,'m3');o=Writer(70,'frozen')
 o.add('_order',0,[0],z(np.argsort(m.mapping).astype('<u2').tobytes()))
 for k,arr in m.idx.items():
  for i,sh,off,n in arr:
   m.file.seek(off);data=m.file.read(n)
   if k==K:
    assert data[:1]==b'P'
    u,data=unframe(data[1:])
    if i==0:U=u;o.add('_vector',0,[0],U)
    assert u==U
   o.add(k,i,sh,data)
 o.add('_fix',0,[0],open('70.fix','rb').read())
 o.finish();assert o.n==70426624 and os.stat(o.name).st_size*8/o.n<=2.75
class Frozen(Model):
 def __init__(self):
  super().__init__(70,'frozen')
  def read(k):
   _,_,o,n=self.idx.pop(k)[0];self.file.seek(o);return self.file.read(n)
  self.u=read('_vector');f=read('_fix')
  self.opts=np.frombuffer(f,'<f4',3);self.B=np.frombuffer(f,'<f2',512,12).astype('f')
  self.bias=np.frombuffer(f,'<f2',offset=1036).astype('f').reshape(6,512)
 def stream(self,k):
  if k!=K:yield from super().stream(k);return
  for i,sh,o,n in self.idx[k]:
   self.file.seek(o);yield i,unpack(sh,b'P'+frame(self.u)+self.file.read(n))
 def branches(self,ids):
  self.adjust=lambda x,l:x
  a=super().hidden(ids)
  self.adjust=lambda x,l:x+self.bias[l]
  b=super().hidden(ids)
  t,u,v=self.opts
  return a,t*a+u*(b-a)+v*self.B
 def hidden(self,ids):return self.branches(ids)[1]
if __name__=='__main__':
 repack()
 m=Frozen();ids=np.load('hold.npy')
 h=[]
 for batch in np.array_split(ids,6):
  h.append(np.stack(m.branches(batch)));print('body',len(h),flush=True)
 x=np.concatenate(h,1);y=m.mapping[ids[:,1:].ravel()]
 den=np.full((2,len(y)),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=truth.copy()
 for i,w in m.stream(K):
  for j in range(0,len(y),512):
   sl=slice(j,j+512);a=x[:,sl]@w.T;z=y[sl];ix=np.where((z>=i)&(z<i+len(w)))[0]
   truth[:,j+ix]=a[:,ix,z[ix]-i];den[:,sl]=np.logaddexp(den[:,sl],logsumexp(a,2));hi=a.max(2);pred[:,sl]=np.where(hi>mx[:,sl],i+a.argmax(2),pred[:,sl]);mx[:,sl]=np.maximum(mx[:,sl],hi)
 np.save('frozen_scores',np.stack([den-truth,pred==y]))
 print(np.exp((den-truth).mean(1)),(pred==y).mean(1),flush=True)
