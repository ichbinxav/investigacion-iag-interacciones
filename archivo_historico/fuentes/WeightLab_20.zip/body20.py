from code20 import *
from pathlib import Path
import gc
def clean():gc.collect();C.CDLL(None).malloc_trim(0)
def scale(s):
 return np.exp2(np.clip(np.rint(np.log2(s/np.median(s))*32),-96,96).astype('f')/64)
def tc20(w,b):return enc(w,b,1.35)[0]
def lin20(k,x,l,st,aux):
 d,n=info[k+'.weight'][3];y=np.empty((3,R,d),'f')
 label='down' if 'down_proj' in k else 'mlp' if 'mlp' in k else 'o' if 'o_proj' in k else 'qkv'
 sc=scale(st[label])
 high=l<4 or 'attn' in k
 for i in range(0,d,1024):
  end=min(i+1024,d);w=raw(k+'.weight',l,i,end)
  z=y[:,:,i:end];q=tc20(w,4)
  z[0]=mm(x[0],q)
  if high:z[1]=mm(x[1],q)
  else:
   low=tc20(w,3)
   if label=='down':
    # fixed positions from the WL19 adaptation
    ids0=np.load(f'learn19_{l}.npz')['rows'+str(i//2048*2048)].astype(int)-i%2048
    take=ids0[(ids0>=0)&(ids0<len(w))]
    low[take]=q[take];aux['old'+str(i)]=take.astype('u2')
   z[1]=mm(x[1],low);del low
  del q
  v=tc20(w*sc,4 if high else 3)/sc
  if not high and label=='down':
   h=tc20(w*sc,4)/sc
   r=np.sum(((w-v)*st[label])**2,1)-np.sum(((w-h)*st[label])**2,1)
   take=np.argsort(r)[-len(w)//16:];v[take]=h[take];aux['new'+str(i)]=take.astype('u2');del h
  z[2]=mm(x[2],v);del v,w
 if k+'.bias' in info:y+=raw(k+'.bias',l)
 return y
def block(x,l,st,aux):
 k=f'model.layers.{l}.';a=norm(x,raw(k+'input_layernorm.weight',l),1e-6)
 q,h,v=[lin20(k+'self_attn.'+p+'_proj',a,l,st,aux) for p in 'qkv']
 y=attention(q,h,v,cfg,len(seq)*3,24).reshape(3,R,D)
 x=x+lin20(k+'self_attn.o_proj',y,l,st,aux)
 del q,h,v,y
 a=norm(x,raw(k+'post_attention_layernorm.weight',l),1e-6)
 u=lin20(k+'mlp.gate_proj',a,l,st,aux);u*=expit(u);u*=lin20(k+'mlp.up_proj',a,l,st,aux)
 return x+lin20(k+'mlp.down_proj',u,l,st,aux)
if __name__=='__main__':
 start=max([i for i in range(28) if Path(f'st20_{i}.npy').exists()]+[-1])
 if start<0:
  x=np.stack([tc20(embed(seq[:,:-1].ravel()),4)]*3)
 else:x=np.load(f'st20_{start}.npy')
 for l in range(start+1,28):
  wait(f'stat20_{l}.npz');st=np.load(f'stat20_{l}.npz');aux={};t=time.time()
  old=x[2].copy();x=block(x,l,st,aux);clean()
  assert np.isfinite(x).all()
  np.save(f'update20_{l}.npy',(x[2]-old).astype('f2'))
  np.savez(f'rows20_{l}.npz',**aux)
  np.save('next20.npy',x);os.replace('next20.npy',f'st20_{l}.npy')
  if l:os.remove(f'st20_{l-1}.npy')
  a=norm(x[:,M:M+48],1,1e-6)
  print(l,round(time.time()-t,1),np.round((a*a[0]).mean((1,2)),4),flush=True)
