from fast import *
from pathlib import Path
import gc
def trim():
 gc.collect();C.CDLL(None).malloc_trim(0)
train=np.load('train.npy');idx=train[:,:-1].ravel()
assert len(idx)==16384
def init():
 a=np.empty((len(idx),D),'f')
 for j in np.unique(idx//8192):
  p=('' if j<13 else '/tmp/')+'E'+str(j);t=np.memmap(p,'<u2','r').reshape(-1,D)
  sel=idx//8192==j;a[sel]=bf(t[idx[sel]%8192])
 return a
def stat(x):
 return np.sqrt(np.einsum('ij,ij->j',x,x)/len(x)+1e-14)
def fwd(x,l):
 k=f'model.layers.{l}.';o=raw(k+'input_layernorm.weight',l)
 qkv=[];stats={};s=0
 weights=[]
 for p in 'qkv':
  key=k+'self_attn.'+p+'_proj.'
  weights.append((raw(key+'weight',l,0,info[key+'weight'][3][0]),raw(key+'bias',l)))
 for j in range(0,len(x),1024):
  a=norm(x[j:j+1024],o,1e-6);s=s+stat(a)**2
  q,h,v=[mm(a,W)+b for W,b in weights]
  qkv.append(attention(q,h,v,cfg,len(a)//32,32))
 stats['qkv']=np.sqrt(s/16)
 del weights,q,h,v
 a=np.vstack(qkv);del qkv;trim()
 stats['o']=stat(a)
 x+=mm(a,raw(k+'self_attn.o_proj.weight',l,0,D))
 for j in range(0,len(x),1024):a[j:j+1024]=norm(x[j:j+1024],raw(k+'post_attention_layernorm.weight',l),1e-6)
 stats['mlp']=stat(a)
 down=np.empty((D,18944),"f")
 for z in range(0,D,512):down[z:z+512]=raw(k+"mlp.down_proj.weight",l,z,z+512)
 ds=[]
 for i in range(0,18944,2048):
  end=min(i+2048,18944)
  gate=raw(k+'mlp.gate_proj.weight',l,i,end)
  up=raw(k+'mlp.up_proj.weight',l,i,end)
  wd=np.empty((D,end-i),"f")
  wd[:]=down[:,i:end]
  s=0
  for j in range(0,len(x),4096):
   aa=a[j:j+4096];u=mm(aa,gate);u*=expit(u);u*=mm(aa,up)
   s=s+stat(u)**2;x[j:j+4096]+=mm(u,wd);del u
  ds.append(np.sqrt(s/4))
 stats['down']=np.concatenate(ds);stats['out']=stat(x)
 return x,stats
if __name__=='__main__':
 start=max([i for i in range(28) if Path(f'/tmp/cal20_{i}.npy').exists()]+[-1])
 x=init() if start<0 else np.load(f'/tmp/cal20_{start}.npy')
 for l in range(start+1,28):
  t=time.time();x,stats=fwd(x,l);trim();assert np.isfinite(x).all()
  np.save('/tmp/temp20.npy',x);os.replace('/tmp/temp20.npy',f'/tmp/cal20_{l}.npy')
  np.savez('new20.npz',**stats);os.replace('new20.npz',f'pending20_{l}.npz')
  if l:os.remove(f'/tmp/cal20_{l-1}.npy')
  print(l,round(time.time()-t,1),float(np.mean(x*x)),flush=True)
 for l in range(28):
  if Path(f'pending20_{l}.npz').exists():os.replace(f'pending20_{l}.npz',f'stat20_{l}.npz')
