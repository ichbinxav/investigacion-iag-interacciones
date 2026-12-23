from lab import *
from scipy.linalg import svd
ids=np.stack(sample("test7",24)[7:]);B,T=len(ids),24;N=B*T;M=48;J=2
def init14():
 x=np.empty((N,D),'f');idx=ids[:,:-1].ravel()
 for j in range(3):
  t=np.memmap('E'+str(j),'<f2','r',shape=(8192,D));sel=idx//8192==j;x[sel]=t[idx[sel]%8192]
 return np.stack([x]+[quant(x)]*(J-1))
def lin(k,x):
 q=read(k+'.qweight');s=read(k+'.scales')
 assert np.all(read(k+'.qzeros')==0x77777777) and np.all(read(k+'.g_idx')==np.arange(len(q)*8)//128)
 n,d=q.shape;n*=8;y=np.zeros((J,N,d),'f')
 for i in range(0,n,2048):
  end=min(n,i+2048);w=np.empty((end-i,d),'f')
  lib.unpack(q[i//8:].ctypes.data,s[i//128:].ctypes.data,w.ctypes.data,end-i,d)
  a=np.ascontiguousarray(x[:,:,i:end]);y[0]+=a[0]@w
  b=3 if 'self_attn' in k or ('down_proj' in k and i<8192) else 2
  v=quant(w,b);del w
  y[1:]+=(a[1:].reshape(-1,end-i)@v).reshape(J-1,N,d);del v
 if k+'.bias' in info:y+=read(k+'.bias').astype('f')
 return y
def forward(x,l):
 k=f'model.layers.{l}.';a=norm(x,read(k+'input_layernorm.weight').astype('f'),1e-6)
 q,h,v=[lin(k+'self_attn.'+p+'_proj',a) for p in 'qkv']
 y=attention(q,h,v,cfg,B*J,T).reshape(J,N,D)
 x=x+lin(k+'self_attn.o_proj',y)
 a=norm(x,read(k+'post_attention_layernorm.weight').astype('f'),1e-6)
 u=lin(k+'mlp.gate_proj',a);u*=expit(u);u*=lin(k+'mlp.up_proj',a)
 return x+lin(k+'mlp.down_proj',u)
def unit(x):return x/np.sqrt((x*x).mean(1,keepdims=True)+1e-6)
if __name__=='__main__':
 start=max([l for l in range(28) if os.path.exists(f'study15/l{l}.npz')]+[-1])
 x=init14() if start<0 else np.load(f'study15/l{start}.npz')['x']
 for l in range(start+1,28):
  for *_,p in spans(l):wait(p)
  t=time.time();x=forward(x,l)
  c=np.load(f'layer{l}.npz')['c'][-2:].astype('f');x[1]+=x[1]*c[0]+c[1]
  assert np.isfinite(x).all()
  old=np.load(f'study14/l{l}.npz')['x'][:2,-24:]
  print(l,round(time.time()-t,2),np.linalg.norm(old-x[:,:24])/np.linalg.norm(old),flush=True)
  np.savez('study15/tmp.npz',x=x);os.replace('study15/tmp.npz',f'study15/l{l}.npz')
  for *_,p in spans(l):os.remove(p)
