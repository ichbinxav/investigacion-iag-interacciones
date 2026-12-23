from source16 import *
from model import np,norm,attention,expit,bf
import ctypes as C
lib=C.CDLL('./kernel.so');lib.reduce.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int]
cfg=json.load(open('config.json'))
def wait(p):
 while not os.path.exists(p):time.sleep(1)
def quant(w,b):
 assert w.flags.c_contiguous and w.dtype==np.float32 and w.size%128==0
 y=np.empty_like(w);lib.reduce(w.ctypes.data,y.ctypes.data,w.size,b,1);return y
def sample(name):
 z=np.load(name+'.npy');out=[]
 for r in z:
  for i in range(len(r)-24):
   if max(r[i:i+24])<24576:
    out.append(r[i:i+25]);break
 return out
ids=np.stack(sample('cal7')+sample('test7'));B,T=len(ids),24;N=B*T;M=9*T;D=3584;J=4
assert B==17
def init():
 x=np.empty((N,D),'f');idx=ids[:,:-1].ravel()
 for j in range(3):
  p=emb(j)[3];wait(p);t=np.memmap(p,'<u2','r',shape=(8192,D));sel=idx//8192==j;x[sel]=bf(t[idx[sel]%8192])
 return np.stack([x,quant(x,4),quant(x,2),quant(x,2)])
def raw(k,l,start=0,end=None):
 i,a,b,shape=info[k]
 if len(shape)==2:
  a+=start*shape[1]*2;b=a+(end-start)*shape[1]*2;shape=(end-start,shape[1])
 v=[]
 for f,u,r,p in spans(l):
  if i!=f or a>=r or b<=u:continue
  t=max(a,u);v.append(np.memmap(p,'<u2','r',offset=t-u,shape=((min(r,b)-t)//2,)))
 return bf(np.concatenate(v).reshape(shape))
def lin(k,x,l):
 d,n=info[k+'.weight'][3];y=np.empty((J,N,d),'f')
 for i in range(0,d,2048):
  end=min(i+2048,d);w=raw(k+'.weight',l,i,end)
  y[0,:,i:end]=x[0]@w.T
  four=quant(w,4)
  y[1,:,i:end]=x[1]@four.T
  b=3 if 'v_proj' in k or ('o_proj' in k and l<16) else 2
  low=quant(w,b);del w
  if l<4:
   y[2,:,i:end]=x[2]@low.T;y[3,:,i:end]=x[3]@four.T
  else:y[2:,:,i:end]=(x[2:].reshape(-1,n)@low.T).reshape(2,N,-1)
  del low,four
 if k+'.bias' in info:y+=raw(k+'.bias',l)
 return y
def block(x,l):
 k=f'model.layers.{l}.';a=norm(x,raw(k+'input_layernorm.weight',l),1e-6)
 q,h,v=[lin(k+'self_attn.'+p+'_proj',a,l) for p in 'qkv']
 y=attention(q,h,v,cfg,B*J,T).reshape(J,N,D)
 x=x+lin(k+'self_attn.o_proj',y,l)
 a=norm(x,raw(k+'post_attention_layernorm.weight',l),1e-6)
 u=lin(k+'mlp.gate_proj',a,l);u*=expit(u);u*=lin(k+'mlp.up_proj',a,l)
 return x+lin(k+'mlp.down_proj',u,l)
if __name__=='__main__':
 start=max([l for l in range(28) if os.path.exists(f's{l}.npz')]+[-1])
 x=init() if start<0 else np.load(f's{start}.npz')['x']
 for l in range(start+1,28):
  for *_,p in spans(l):wait(p)
  t=time.time();x=block(x,l)
  if l==27:np.save('norm.npy',raw('model.norm.weight',l))
  assert np.isfinite(x).all()
  np.savez('next.npz',x=x);os.replace('next.npz',f's{l}.npz')
  u=x[:,-144:];u=u/np.linalg.norm(u,axis=2,keepdims=True)
  print(l,round(time.time()-t,1),np.median((u*u[0]).sum(2),axis=1),flush=True)
  for *_,p in spans(l):os.remove(p)
