from baseline26 import *
from pack import Writer,unpack
import e8
from scipy.linalg import hadamard
def rotation(x,k):
 if k==0:return x
 s=np.random.default_rng(k).choice([-1,1],128).astype('f')
 H=hadamard(128).astype('f')/np.sqrt(np.float32(128))
 return ((x.reshape(-1,128)*s)@H).reshape(x.shape)
def unrotate(x,k):
 if k==0:return x
 s=np.random.default_rng(k).choice([-1,1],128).astype('f')
 return ((x.reshape(-1,128)@hadamard(128).astype('f'))*(s/np.sqrt(np.float32(128)))).reshape(x.shape)
def recover(b,sh):
 if b[:1]==b'W':return unrotate(e8.recover(b[2:],sh),b[1])
 return unpack(sh,b)
class Fresh(Model):
 def __init__(self,name):super().__init__(70,name)
 def stream(self,k):
  for i,sh,o,n in self.idx[k]:
   self.file.seek(o);yield i,recover(self.file.read(n),sh)
def body():
 fp=cache(Model(70,'fp'));ids=np.load('cal.npy')
 def select(k,w,x):
  cand=[]
  for seed in (0,25,26):
   plan=e8.factor(rotation(x[:1024],seed),.025)
   blob=b'W'+bytes([seed])+e8.matrix(rotation(w,seed),plan,int(w.size*3.86/8)-2)[0]
   v=recover(blob,w.shape);d=x[1024:]@(w-v).T
   cost=np.mean(d*d);cand.append((cost,seed,blob))
  cost,s,blob=min(cand)
  print(k,[float(c[0]) for c in cand],s,len(blob),flush=True)
  Path(k+'.q').write_bytes(blob)
  return w
 fp.hidden(ids,select)
def write(name,full,src):
 w=Writer(70,name);w.add('_order',0,[0],z(np.argsort(src.mapping).astype('<u2').tobytes()))
 for k,arr in full.idx.items():
  if 'layers' in k and len(arr[0][1])==2:
   w.add(k,0,arr[0][1],Path(k+'.q').read_bytes())
  elif 'embed' in k:
   for j,sh,o,n in src.idx[k]:
    w.add(k,j,sh,Path(k+str(j)+'.q').read_bytes())
  else:
   v=full.weight(k);w.add(k,0,list(v.shape),b'F'+v.astype('<f2').tobytes())
 w.finish();assert w.n==full.total and os.stat(w.name).st_size*8/w.n<=2.5
if __name__=='__main__':body()
