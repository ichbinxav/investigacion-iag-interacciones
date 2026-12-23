from apply6 import Chosen
from pack import Writer
from signs import decode25,patterns
from trellis import encode
from scipy.linalg import solve_triangular
import numpy as np,time,sys,os,json
class Full(Chosen):
 def stream(self,k):
  if 'layers' not in k or not k.endswith('weight') or len(self.idx[k][0][1])!=2:yield from super().stream(k);return
  for i,sh,o,n in self.idx[k]:
   self.file.seek(o);buf=self.file.read(n)
   assert buf[:2]==b'W5'
   rows,d=sh;r=buf[2];end=3+rows*d//128*50
   w=decode25(np.frombuffer(buf[3:end],'u1').reshape(-1,50),3,16).reshape(sh)
   if r:
    z=np.frombuffer(buf[end:],'<f2').astype('f')
    w+=z[:rows*r].reshape(rows,r)@z[rows*r:].reshape(r,d)
   yield i,w
def quant(w,x):
 out=[];v=np.sqrt(np.mean(x*x,axis=0)+1e-8);v=v/np.mean(v);v=np.clip(v,.2,5)
 for j in range(0,len(w),128):
  a=w[j:j+128];loss=np.full(a.size//128,np.inf)
  for i,s in enumerate(patterns[:16]):
   _,o=encode(a.reshape(-1,128)*s,3)
   u=o[:,:2].copy().view('<u2').ravel()
   o[:,:2]=((u&32760)|(i&7)|((i//8)<<15)).astype('<u2').view('u1').reshape(-1,2)
   err=decode25(o,3,16).reshape(a.shape)-a
   l=(err**2*v).reshape(-1,128).sum(1)
   if not i:best=o.copy()
   take=l<loss;loss[take]=l[take];best[take]=o[take]
  out.append(best)
 return np.vstack(out)
def build():
 src=Chosen('negative');ws=[Writer(70,k) for k in ('plain','joint')]
 for writer in ws:
  for k,arr in src.idx.items():
   if 'layers' in k and len(arr[0][1])==2:continue
   for i,sh,o,n in arr:src.file.seek(o);writer.add(k,i,sh,src.file.read(n))
  writer.add('_order',0,[0],__import__('codec').z(np.argsort(src.mapping).astype('<u2').tobytes()))
  writer.add('_shared',0,[0],src.u.tobytes()+src.P.astype('<f2').tobytes()+np.float32(src.t).tobytes())
 ids=np.load('cal.npy')[:6];target={}
 def teacher(k,w,x):target[k]=x@w.T;return w
 src.hidden(ids,teacher)
 rng=np.random.default_rng(25)
 def hook(k,w,x):
  o=quant(w,x);q=decode25(o,3,16).reshape(w.shape)
  ws[0].add(k,0,list(w.shape),b'W5\x00'+o.tobytes())
  # Ridge regression targeting teacher outputs using previously corrected layers.
  e=target.pop(k)-x@q.T;d=x.shape[1];r=18
  G=x.T@x;G.flat[::d+1]+=max(.15*np.mean(G.diagonal()),1e-6)
  L=np.linalg.cholesky(G)
  Z=solve_triangular(L,x.T@e,lower=True)
  V=Z@rng.standard_normal((len(w),r+10),dtype='f')
  for _ in range(2):
   V=np.linalg.qr(V)[0];V=Z@(Z.T@V)
  V=np.linalg.qr(V)[0];U,S,H=np.linalg.svd(V.T@Z,full_matrices=False)
  a=(H[:r].T*S[:r]).astype('<f2')
  b=solve_triangular(L.T,V@U[:,:r],lower=False).T.astype('<f2')
  ws[1].add(k,0,list(w.shape),b'W5'+bytes([r])+o.tobytes()+a.tobytes()+b.tobytes())
  z=q+a.astype('f')@b.astype('f')
  print(k,float(np.mean(e**2)),float(np.mean((x@(w-z).T)**2)),flush=True)
  return z
 h=src.hidden(ids,hook)
 for writer in ws:writer.finish();assert writer.n==70426624
 assert np.max(abs(Full('joint').hidden(ids)-h))<1e-4
def evaluate(mode):
 m=Full(mode);ids=np.load('hold.npy');loss=[];acc=[];start=time.time()
 for batch in np.array_split(ids,3):
  r=m.eval(batch);loss.extend(r['loss']);acc.append(r['accuracy'])
 ans=dict(mode=mode,bytes=m.bytes,bpw=8*m.bytes/m.total,loss=loss,ppl=np.exp(np.mean(loss)),top1=np.mean(acc),seconds=time.time()-start)
 json.dump(ans,open(mode+'.json','w'));print(mode,ans['bpw'],ans['ppl'],ans['top1'],flush=True)
if __name__=='__main__':
 if 'build' in sys.argv:build()
 for k in ['plain','joint']:
  if k in sys.argv:evaluate(k)
