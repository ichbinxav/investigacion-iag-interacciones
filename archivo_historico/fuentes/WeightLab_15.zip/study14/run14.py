from lab import *
from scipy.linalg import svd
ids=np.stack(sample('cal7',2)+sample('test7',8));B,T=10,24;N=B*T;M=48;J=5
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
def restore(x,target,k,anchor):
 # Estimate normalized residual coefficients from calibration only
 a=unit(x);features=unit(anchor)/np.float32(np.sqrt(D))
 e=unit(target[:M])-a[:M]
 V=svd(e,full_matrices=False)[2][:k]
 H=features[:M]
 A=fp(H.T@np.linalg.solve(H@H.T+.1*np.eye(M),e@V.T))
 V=fp(V)
 rms=np.sqrt((x*x).mean(1,keepdims=True)+1e-6)
 return x+((features@A)@V)*rms,A.astype('f2'),V.astype('f2')
if __name__=='__main__':
 start=max([l for l in range(28) if os.path.exists(f'study14/l{l}.npz')]+[-1])
 x=init14() if start<0 else np.load(f'study14/l{start}.npz')['x']
 for l in range(start+1,28):
  for *_,p in spans(l):wait(p)
  t=time.time();prev=x;x=forward(x,l)
  c=np.load(f'layer{l}.npz')['c'][-2:].astype('f');x[1:]+=x[1:]*c[0]+c[1]
  pars={'c':c.astype('f2')}
  for j,k in [(2,4),(3,48),(4,4)]:
   x[j],pars[f'A{j}'],pars[f'V{j}']=restore(x[j],x[0],k,prev[j] if j==4 else x[j])
  assert np.isfinite(x).all()
  np.savez('study14/tmp.npz',x=x,**pars);os.replace('study14/tmp.npz',f'study14/l{l}.npz')
  print(l,round(time.time()-t,2),np.round([np.median((unit(x[0])[144:]*unit(y)[144:]).mean(1)) for y in x],4),flush=True)
  for *_,p in spans(l):os.remove(p)
