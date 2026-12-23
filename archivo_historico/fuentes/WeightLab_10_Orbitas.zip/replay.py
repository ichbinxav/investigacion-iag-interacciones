"""Portable forward path. No uncompressed checkpoint or calibration inputs required."""
import numpy as np
from vocab import read_emb,wait,atomic,D,T,V
from model import attention,norm,expit
from paths import out
from blocks import decode,fix
import os,json,time,resource,sys
def replay_block(x,l,tw,cfg,n,policies):
 k=f'model.layers.{l}.'
 def weight(k):
  return decode(out/(k+'.e8'))
 def linear(key,x):
  y=x@weight(key)
  if key+'.bias' in tw:y+=tw[key+'.bias']
  return y
 a=norm(x,tw[k+'input_layernorm.weight'],1e-6)
 q,h,v=[linear(k+'self_attn.'+p+'_proj',a) for p in 'qkv']
 y=attention(q,h,v,cfg,len(a)//n,n)
 del q,h,v
 x+=linear(k+'self_attn.o_proj',y)
 del y
 a=norm(x,tw[k+'post_attention_layernorm.weight'],1e-6)
 u=linear(k+'mlp.gate_proj',a)
 w=weight(k+'mlp.up_proj')
 for i in range(0,len(u),512):
  sl=slice(i,i+512)
  u[sl]*=expit(u[sl])
  u[sl]*=a[sl]@w
 del a,w
 x+=linear(k+'mlp.down_proj',u)
 del u
 z=x.reshape(len(policies),-1,D)
 for j,policy in enumerate(policies):
  use=policy=='acc' or policy=='local' or (policy=='early' and l<14) or (policy=='late' and l>=14)
  if use:
   f=np.load(out/f'c{3 if policy=="local" else 2}_{l}.npy')
   z[j]+=fix(z[j],f)
 assert np.isfinite(z).all()
 return z
def baseweights():
 with np.load(out/'tiny.npz') as z:tw={k:v.astype('f') for k,v in z.items()}
 return tw,json.load(open(out/'config.json'))
def forward(ids,policies=('acc',)):
 tw,cfg=baseweights()
 x=read_emb(ids,False)[[0]*len(policies)]
 for l in range(28):
  x=replay_block(x.reshape(-1,D),l,tw,cfg,ids.shape[1],policies)
 return x
def extend(stream):
 ids=np.vstack([np.load('extra.npy')[:8],np.load('test7.npy')[:1]])[:,:-1]
 tw,cfg=baseweights()
 st=0
 x=read_emb(ids,False)[[0]*3]
 policies=['none','acc','local']
 if (out/'replay.npz').exists():
  with np.load(out/'replay.npz') as z:
   x=z['x'];st=int(z['l'])+1;policies=list(map(str,z['policies']))
 for l in range(st,int(os.environ.get("WL_EXTSTOP","28"))):
  if stream:
   wait(out/f'done{l}')
   # Late in the streaming run, avoid overlap with training on low-memory hosts.
   if l>=14 and not (out/'done27').exists() and os.environ.get('PAUSELATE','0')=='1':
    print('paused at',l,flush=True);return
  t=time.monotonic()
  if l==14:
   x=x[[0,1,2,1,0]]
   policies+=['early','late']
  x=replay_block(x.reshape(-1,D),l,tw,cfg,T,policies)
  np.savez(out/'extmp.npz',x=x,l=l,policies=policies)
  (out/'extmp.npz').replace(out/'replay.npz')
  print(l,round(time.monotonic()-t,2),np.std(x),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
if __name__=='__main__':extend('--stream' in sys.argv)
