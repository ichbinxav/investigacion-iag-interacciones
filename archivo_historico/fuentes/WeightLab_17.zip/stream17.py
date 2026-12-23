from fast import *
from pathlib import Path
import gc
def trim():
 gc.collect();C.CDLL(None).malloc_trim(0)
train=np.load('train.npy');T0=32;N0=16384
# Training plus development and evaluation, isolated causal sequences
idx=np.concatenate([train[:,:-1].ravel(),ids[:,:-1].ravel()])
def init17():
 a=np.empty((len(idx),D),'f')
 for j in np.unique(idx//8192):
  p='E'+str(j);wait(p);t=np.memmap(p,'<u2','r').reshape(-1,D)
  sel=idx//8192==j;a[sel]=bf(t[idx[sel]%8192]);del t
 return quant(a,2)
def scaled(a):
 return a/np.sqrt((a*a).mean(-1,keepdims=True)+1e-6)
def fwd(x,l):
 k=f'model.layers.{l}.';o=raw(k+'input_layernorm.weight',l)
 qkv=[]
 for j in range(0,len(x),1024):
  end=min(len(x),j+1024)
  if j<N0:end=min(end,N0)
  a=norm(x[j:end],o,1e-6)
  if j==0:
   weights=[]
   for p in 'qkv':
    key=k+'self_attn.'+p+'_proj.'
    weights.append((quant(raw(key+'weight',l,0,info[key+'weight'][3][0]),4 if l<4 else 3 if p=='v' else 2),raw(key+'bias',l)))
  q,h,v=[mm(a,W)+b for W,b in weights]
  t=T0 if j<N0 else T
  qkv.append(attention(q,h,v,cfg,len(a)//t,t))
 del weights,q,h,v
 a=np.vstack(qkv);del qkv;trim()
 x+=mm(a,quant(raw(k+'self_attn.o_proj.weight',l,0,D),4 if l<4 else 3 if l<16 else 2))
 del a;trim()
 a=np.empty_like(x)
 for j in range(0,len(x),1024):a[j:j+1024]=norm(x[j:j+1024],raw(k+'post_attention_layernorm.weight',l),1e-6)
 bits=4 if l<4 else 2
 down=raw(k+'mlp.down_proj.weight',l,0,D)
 for i in range(0,18944,2048):
  end=min(i+2048,18944)
  gate=quant(raw(k+'mlp.gate_proj.weight',l,i,end),bits)
  up=quant(raw(k+'mlp.up_proj.weight',l,i,end),bits)
  wd=quant(np.ascontiguousarray(down[:,i:end]),bits)
  for j in range(0,len(x),4096):
   aa=a[j:j+4096]
   u=mm(aa,gate);u*=expit(u)
   u*=mm(aa,up)
   x[j:j+4096]+=mm(u,wd);del u
  del gate,up,wd
 return x
if __name__=='__main__':
 start=max([i for i in range(28) if Path(f'done{i}').exists()]+[-1])
 x=init17() if start<0 else np.load('state'+str(start%2)+'.npy')
 if start<0:
  for j in range(3,19):
   p=Path('E'+str(j))
   if p.exists():p.unlink()
 for l in range(start+1,28):
  for *_,p in spans(l):wait(p)
  t=time.time();x=fwd(x,l);trim();assert np.isfinite(x).all()
  ix=np.random.default_rng(42+l).choice(D,128,replace=False)
  np.save(f'feat{l}.npy',scaled(x)[:,ix].astype('f2'))
  if l==27:np.save('norm.npy',raw('model.norm.weight',l))
  np.save('state'+str(l%2)+'.npy',x)
  print(l,round(time.time()-t,1),float(np.mean(x*x)),flush=True)
  for *_,p in spans(l):os.remove(p)
  Path(f'done{l}').touch()
