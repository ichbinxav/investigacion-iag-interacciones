from source import *
from model import np,norm,attention,expit
import ctypes as C
lib=C.CDLL('./kernel.so');P=C.c_void_p;I=C.c_int
lib.unpack.argtypes=[P,P,P,I,I];lib.reduce.argtypes=[P,P,I,I,I]
cfg=json.load(open('config.json'))
def wait(p):
 while not os.path.exists(p):time.sleep(1)
def read(k):
 i,a,b,shape=info[k];big=k.endswith(('g_idx','qzeros','qweight'))
 _,base,_,p=next(t for t in spans(int(k.split('.')[2])) if t[0]==i) if big else small(i)
 wait(p);return np.memmap(p,'<u4' if big else '<f2','r',offset=a-base,shape=tuple(shape))
def quant(w,b=2,ad=1):
 assert w.flags.c_contiguous and w.dtype==np.float32 and w.size%128==0
 y=np.empty_like(w);lib.reduce(w.ctypes.data,y.ctypes.data,w.size,b,ad);return y
def sample(name,num):
 z=np.load(name+'.npy');out=[]
 for r in z:
  for i in range(len(r)-24):
   if max(r[i:i+24])<24576:
    out.append(r[i:i+25]);break
 return out[:num]
ids=np.stack(sample('cal7',2)+sample('test7',4));B,T=6,24;N=B*T;M=2*T;D=3584
def init():
 x=np.empty((N,D),'f');idx=ids[:,:-1].ravel()
 for j in range(3):
  p=emb(j)[3];wait(p);t=np.memmap(p,'<f2','r',shape=(8192,D));sel=idx//8192==j;x[sel]=t[idx[sel]%8192]
 return np.stack([x,quant(x,2,0)]+[quant(x)]*5)
def linear(k,x):
 q=read(k+'.qweight');s=read(k+'.scales');z=read(k+'.qzeros');g=read(k+'.g_idx')
 assert np.all(z==0x77777777) and np.all(g==np.arange(len(g))//128),k
 n,d=q.shape;n*=8
 y=np.zeros((7,N,d),'f')
 for i in range(0,n,2048):
  end=min(n,i+2048)
  w=np.empty((end-i,d),'f');lib.unpack(q[i//8:].ctypes.data,s[i//128:].ctypes.data,w.ctypes.data,end-i,d)
  a=np.ascontiguousarray(x[:,:,i:end])
  y[0]+=a[0]@w
  y[1]+=a[1]@quant(w,2,0)
  v=quant(w)
  y[2]+=a[2]@v
  if 'self_attn' in k or ('down_proj' in k and i<8192):v=quant(w,3)
  y[3:]+=(a[3:].reshape(-1,end-i)@v).reshape(4,N,d)
  del w,v
 if k+'.bias' in info:y+=read(k+'.bias').astype('f')
 return y
def block(x,l):
 k=f'model.layers.{l}.'
 a=norm(x,read(k+'input_layernorm.weight').astype('f'),1e-6)
 q,h,v=[linear(k+'self_attn.'+p+'_proj',a) for p in 'qkv']
 y=attention(q,h,v,cfg,B*7,T).reshape(7,N,D)
 x=x+linear(k+'self_attn.o_proj',y)
 a=norm(x,read(k+'post_attention_layernorm.weight').astype('f'),1e-6)
 u=linear(k+'mlp.gate_proj',a);u*=expit(u);u*=linear(k+'mlp.up_proj',a)
 return x+linear(k+'mlp.down_proj',u)
def fp(x):return x.astype('f2').astype('f')
def correct(x,l,prev):
 target=x[0,:M];sd=np.sqrt((target**2).mean(0)).clip(.001)
 if l%2==0:prev=fp((target-x[4,:M]).mean(0)*.25)
 x[4]+=prev
 out=[prev]
 for j in [5,6]:
  a=x[j,:M];err=target-a
  gain=np.zeros(D,'f');bias=gain.copy()
  for _ in range(3):
   r=err-a*gain-bias
   bias+=.2*r.mean(0)
   gain+=.2*(r*a).mean(0)/((a*a).mean(0)+sd**2)
  gain=fp(gain.clip(-.15,.15));bias=fp(bias.clip(-sd*.3,sd*.3))
  if j==6:
   keep=((err-a*gain-bias)**2).mean(0)<.85*(err**2).mean(0)
   gain*=keep;bias*=keep
  x[j]+=x[j]*gain+bias;out.extend([gain,bias])
 return np.stack(out)
if __name__=='__main__':
 start=max([l for l in range(28) if os.path.exists(f'layer{l}.npz')]+[-1])
 if start<0:x=init();prev=None
 else:z=np.load(f'layer{start}.npz');x=z['x'];prev=z['c'][0]
 for l in range(start+1,28):
  t=time.time();x=block(x,l);c=correct(x,l,prev);prev=c[0]
  assert np.isfinite(x).all()
  np.savez('next.npz',x=x,c=c.astype('f2'));os.replace('next.npz',f'layer{l}.npz')
  print(l,round(time.time()-t,2),np.sqrt((x*x).mean((1,2))),flush=True)
  for *_,p in spans(l):os.remove(p)
