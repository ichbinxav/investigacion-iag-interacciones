from vocab import *
from source import info,spans,small
from model import norm,attention,expit
import ctypes as C
from scipy import linalg as la
import gc,resource
M=6*T
B=14
N=B*T
cfg=json.load(open(out/'config.json' if (out/'config.json').exists() else 'config.json'))
alpha=.5
rank=24
damp=.25
def valid(x):
 assert np.isfinite(x).all()
def read(k):
 i,a,b,shape=info[k]
 big=k.endswith(('g_idx','qzeros','qweight'))
 _,base,_,p=next(t for t in spans(int(k.split('.')[2])) if t[0]==i) if big else small(i)
 return np.memmap(src/p,'<u4' if big else '<f2','r',offset=a-base,shape=tuple(shape))
def wsource(k):
 q=read(k+'.qweight');s=read(k+'.scales');z=read(k+'.qzeros');g=read(k+'.g_idx')
 assert np.all(z==0x77777777) and np.all(g==np.arange(len(g))//128),k
 n,d=q.shape
 w=np.empty((n*8,d),'f')
 lib=C.CDLL('./kernel.so')
 lib.unpack.argtypes=[C.c_void_p]*3+[C.c_int]*2
 lib.unpack(q.ctypes.data,s.ctypes.data,w.ctypes.data,n*8,d)
 return w
def tiny():
 names=[k for k in info if k.endswith(('.bias','norm.weight'))]
 weights={k:read(k) for k in names}
 assert len(names)==141
 np.savez(out/'tiny.npz',**weights)
 return {k:v.astype('f') for k,v in weights.items()}
def rates(s,r):
 log=np.log2(s.clip(1e-20))
 a,b=-80.,80.
 for _ in range(32):
  t=(a+b)*.5
  if np.mean(np.clip(t+log,1.65,5.7))<r:a=t
  else:b=t
 return np.clip(a+log,1.65,5.7)
def rate(k):
 l=int(k.split('.')[2])
 if '.self_attn.' in k:return 3.0
 # Protect boundary blocks. The down projection sees large outliers.
 return (2.43 if 'down_proj' in k else 2.23)+(.29 if l in (0,27) else 0)
def encode(k,x,w,p):
 d,m=w.shape
 rms=np.sqrt((x*x).mean(0)).clip(1e-8)
 power=np.einsum('ij,ij->i',w,w)/m
 imp=np.sqrt((.75*rms**2+.25*np.mean(rms**2))*power)
 order=np.argsort(-imp,kind='stable').reshape(-1,512)
 r=rates(np.sqrt(np.mean(imp[order]**2,axis=1)),rate(k))
 parts=[struct.pack('<II',d,m),order.astype('<u2').tobytes()]
 tries=0
 for ix,cost in zip(order,r):
  xs=x[:,ix].copy()
  plan=e8.factor(xs,.65 if 'down_proj' in k else .24)
  raw,it=e8.matrix(w[ix].T.copy(),plan,int(cost*m*512/8))
  tries+=it
  parts.extend([struct.pack('<I',len(raw)),raw])
 atomic(p,b''.join(parts))
 return tries
def decode(p):
 with open(p,'rb') as f:
  d,m=struct.unpack('<II',f.read(8))
  order=np.frombuffer(f.read(2*d),'<u2').reshape(-1,512)
  assert np.array_equal(np.sort(order.ravel()),np.arange(d))
  q=np.empty((d,m),'f')
  for ix in order:
   n=struct.unpack('<I',f.read(4))[0]
   q[ix]=e8.recover(f.read(n),(m,512)).T
  assert not f.read(1)
 return q
def linear(k,x):
 t=time.monotonic()
 w=wsource(k)
 p=out/(k+'.e8')
 tries=encode(k,x[0,:M],w,p) if not p.exists() else -1
 m=w.shape[1];y=np.empty((*x.shape[:2],m),'f')
 np.matmul(x[0],w,out=y[0])
 del w
 q=decode(p)
 np.matmul(x[1:].reshape(-1,len(q)),q,out=y[1:].reshape(-1,m))
 if k+'.bias' in tw:y+=tw[k+'.bias']
 print('linear',k,tries,p.stat().st_size,round(p.stat().st_size*8/q.size,4),round(time.monotonic()-t,2),flush=True)
 return y
def block(x,l):
 k=f'model.layers.{l}.'
 a=norm(x,tw[k+'input_layernorm.weight'],1e-6)
 q,h,v=[linear(k+'self_attn.'+p+'_proj',a) for p in 'qkv']
 y=attention(q,h,v,cfg,B*len(x),T).reshape(len(x),N,D)
 del a,q,h,v
 x=x+linear(k+'self_attn.o_proj',y)
 del y
 a=norm(x,tw[k+'post_attention_layernorm.weight'],1e-6)
 u=linear(k+'mlp.gate_proj',a)
 u*=expit(u)
 u*=linear(k+'mlp.up_proj',a)
 del a
 x+=linear(k+'mlp.down_proj',u)
 return x
def rms(x):
 return np.sqrt(np.einsum('ij,ij->i',x,x)[:,None]/x.shape[1]+1e-6)
def fit(x,err):
 s=rms(x)
 z=(x/s).astype('d');r=(err/s).astype('d')
 K=z@z.T
 lam=damp*np.trace(K)/len(K)
 # Whiten in sample space, reduced-rank ridge, recover normalized right vectors.
 d,P=la.eigh(K,check_finite=False)
 assert d.min()>-1e-4
 d=d.clip(0)
 R=P.T@r
 H=R*np.sqrt(d/(d+lam))[:,None]
 ev,F=la.eigh(H@H.T,subset_by_index=[len(K)-rank,len(K)-1],check_finite=False)
 v=(F.T@H)/np.sqrt(ev.clip(1e-14))[:,None]
 u=z.T@(P@((R@v.T)/(d+lam)[:,None]))
 g=np.sqrt(np.linalg.norm(v,axis=1).clip(1e-12)/np.linalg.norm(u,axis=0).clip(1e-12))
 f=np.stack([(u*g).T,v/g[:,None]]).astype('<f2')
 valid(f)
 return f
def fix(x,f,a=alpha):
 u,v=f.astype('f')
 return ((x@u.T)@v)*a
def diagnostics(x,y,z,c):
 # x incoming, y after block before correction, z after; c separate correction
 def dot(a,b):return float(np.einsum('ij,ij->',a,b,dtype='d'))
 rows=[]
 for j in range(len(x)-1):
  for i in range(B):
   sl=slice(T*i,T*(i+1))
   e=x[j+1,sl]-x[0,sl];b=y[j+1,sl]-y[0,sl];a=z[j+1,sl]-z[0,sl];d=b-e;u=c[j,sl]
   rows.append([j+1,i,dot(e,e),dot(d,d),dot(e,d),dot(b,b),dot(b,u),dot(u,u),dot(a,a),dot(e,u),dot(y[0,sl],y[0,sl]),dot(a/rms(y[j+1,sl]),a/rms(y[j+1,sl])),dot(b/rms(y[j+1,sl]),b/rms(y[j+1,sl]))])
 return np.array(rows)
def correct(x,y,l):
 z=y.copy()
 c=np.zeros_like(y[1:])
 for j in [2,3]:
  err=y[0,:M]-y[j,:M]
  if j==3:err-=x[0,:M]-x[j,:M]
  f=fit(y[j,:M],err)
  np.save(out/f'c{j}_{l}.npy',f)
  c[j-1]=fix(y[j],f)
  z[j]+=c[j-1]
 stats=diagnostics(x,y,z,c)
 np.save(out/f'stats{l}.npy',stats)
 return z
def train(clean=False):
 global tw
 for i in [1,2]:wait(src/f'small{i}');check(src/f'small{i}')
 tw=tiny()
 st=0
 wait(out/'init.npy')
 x=np.load(out/'init.npy')[[0,1,1,1]]
 if (out/'state.npz').exists():
  with np.load(out/'state.npz') as prev:st=int(prev['l'])+1;x=prev['x']
 for l in range(st,int(os.environ.get("WLSTOP",28))):
  for *_,p in spans(l):wait(src/p);check(src/p)
  t=time.monotonic()
  y=block(x,l)
  valid(y)
  z=correct(x,y,l);valid(z)
  np.savez(out/'next.npz',x=z,l=l)
  (out/'next.npz').replace(out/'state.npz')
  print('BLOCK',l,round(time.monotonic()-t,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,np.sqrt(np.mean(z[:,M:]**2,axis=(1,2))),np.linalg.norm(z[1:,M:]-z[0,M:],axis=(1,2))/np.linalg.norm(z[0,M:]),flush=True)
  x=z;del y,z
  if clean:
   for *_,p in spans(l):(src/p).unlink()
  (out/f'done{l}').touch()
if __name__=='__main__':train('--clean' in sys.argv)
