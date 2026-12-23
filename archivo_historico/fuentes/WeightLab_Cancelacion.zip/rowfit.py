from apply6 import *
def source(m):
 for i,sh,o,n in m.idx[K]:
  m.file.seek(o);b=m.file.read(n)
  u,b=unframe(b[1:]);a,b=unframe(b)
  yield i,np.frombuffer(u,'<f4'),np.frombuffer(a,'<f4'),b,sh
def fit():
 m=Model(70,'v4c');R=original();order=np.argsort(m.mapping)
 X=np.load('v4ccal.npy');Y=np.load('fpcal.npy')
 mu=sum((restored(u,a,b,sh).sum(0,dtype=float) for i,u,a,b,sh in source(m)))/V
 rho=R.mean(0,dtype=float)
 offset=Y@rho-X@mu
 results=[];cost=[]
 for i,u,a,b,sh in source(m):
  r=slice(i,i+len(a));W=restored(u,a,b,sh)
  d=(X@u).astype(float);dd=d@d
  z=(X@W.T).astype(float);zc=z-np.outer(d,d@z/dd)
  target=Y@R[order[r]].astype('f').T-offset[:,None]
  for j,err in enumerate([target-z,X@(R[order[r]].astype('f')-W).T-X@(rho-mu)[:,None]]):
   scale=(zc*err).sum(0)/((zc*zc).sum(0)*1.3+len(d)*.05)
   scale=scale.clip(-.6,.6).astype('f2').astype(float)
   da=(d@err-scale*(d@z))/dd
   if not j:cols=[scale,da,d@err/dd]
   else:cols.extend([scale,da])
  results.append(np.stack(cols,1))
 np.save('params',np.vstack(results))
def write_row(mode):
 params=np.load('params.npy');m=Model(70,'v4c');o=Writer(70,mode)
 o.add('_order',0,[0],z(np.argsort(m.mapping).astype('<u2').tobytes()))
 for k,arr in m.idx.items():
  if k==K:continue
  for i,sh,off,size in arr:m.file.seek(off);o.add(k,i,sh,m.file.read(size))
 for i,u,a,b,sh in source(m):
  if i==0:o.add('_shared',0,[0],u.tobytes())
  sc,da,bias,sc0,da0=params[i:i+len(a)].T
  if mode=='rowhead':sc,da=sc0,da0
  if mode=='rowbias':sc,da=sc*0,bias
  alpha=((1+sc)*a+da).astype('<f4')
  o.add(K,i,sh,alpha.tobytes()+sc.astype('<f2').tobytes()+b)
 o.finish();assert o.n==70426624 and os.stat(o.name).st_size*8/o.n<=2.5
class Row(Model):
 def __init__(self,mode):
  super().__init__(70,mode);_,_,off,n=self.idx.pop('_shared')[0];self.file.seek(off);self.u=np.frombuffer(self.file.read(n),'<f4')
 def stream(self,k):
  if k!=K:yield from super().stream(k);return
  for i,sh,o,n in self.idx[k]:
   self.file.seek(o);b=self.file.read(n);h=sh[0];a=np.frombuffer(b,'<f4',h)
   s=np.frombuffer(b,'<f2',h,4*h).astype('f')
   W=unpack(sh,b[6*h:]);yield i,(W-(W@self.u)[:,None]*self.u)*(1+s[:,None])+a[:,None]*self.u
if __name__=='__main__':
 fit()
 for mode in ['rowjoint','rowhead','rowbias']:write_row(mode)
