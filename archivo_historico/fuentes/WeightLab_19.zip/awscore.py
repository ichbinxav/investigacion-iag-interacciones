from experiment import *
from awfetch import aw,parts,path
from pathlib import Path
idx=seq[9:,:-1].ravel();tgt=targets[M:];P=len(idx)
def tensor(k,l):
 i,a,b,s,t=aw[k]
 for f,u,v in parts(l):
  if i==f and u<=a and b<=v:
   return np.memmap(path((f,u,v)),'<u4' if t=='I32' else '<f2','r',offset=a-u,shape=tuple(s))
 raise ValueError(k)
def unpack(q):
 return ((q[:,:,None]>>np.array([0,16,4,20,8,24,12,28],dtype='u4'))&15).astype('f').reshape(len(q),-1)
def lin(k,x,l):
 q=tensor(k+'.qweight',l);s=tensor(k+'.scales',l).astype('f');z=unpack(tensor(k+'.qzeros',l))
 y=[]
 for j in range(0,q.shape[1],256):
  a=slice(j*8,(j+256)*8)
  w=unpack(q[:,j:j+256]).reshape(len(s),128,-1)
  w-=z[:,None,a];w*=s[:,None,a]
  y.append(mm(x,w.reshape(len(q),-1).T))
 y=np.hstack(y)
 if k+'.bias' in aw:y+=tensor(k+'.bias',l)
 return y
def block(x,l):
 k=f'model.layers.{l}.';a=norm(x,tensor(k+'input_layernorm.weight',l).astype('f'),1e-6)
 q,h,v=[lin(k+'self_attn.'+p+'_proj',a,l) for p in 'qkv']
 y=attention(q,h,v,cfg,len(seq)-9,24).reshape(P,D)
 x=x+lin(k+'self_attn.o_proj',y,l)
 a=norm(x,tensor(k+'post_attention_layernorm.weight',l).astype('f'),1e-6)
 u=lin(k+'mlp.gate_proj',a,l);u*=expit(u);u*=lin(k+'mlp.up_proj',a,l)
 return x+lin(k+'mlp.down_proj',u,l)
start=max([i for i in range(-1,28) if os.path.exists(f'awdone{i}')]+[-2])
if start>=-1:x=np.load('awstate.npy')
for l in range(start+1,29):
 for t in parts(l):wait(path(t))
 if l==-1:
  x=np.empty((P,D),'f')
  for j,t in enumerate(parts(l)):
   m=idx//8192==j;x[m]=np.memmap(path(t),'<f2','r').reshape(-1,D)[idx[m]%8192]
 elif l<28:
  x=block(x,l)
  if l==27:x=norm(x,tensor('model.norm.weight',l).astype('f'),1e-6)
 else:
  den=np.full((7,P),-np.inf);true=np.full(P,np.nan);factor=np.array([.4,.55,.7,.85,1.,1.15,1.3],dtype='f')
  for j,t in enumerate(parts(l)):
   w=np.memmap(path(t),'<f2','r').reshape(-1,D)
   z=mm(x,w.astype('f'));m=tgt//8192==j;true[m]=z[m,tgt[m]%8192]
   for b,f in enumerate(factor):den[b]=np.logaddexp(den[b],logsumexp(z*f,1))
  loss=den-true*factor[:,None];assert np.isfinite(loss).all()
  np.savez('awloss.npz',loss=loss,seq=seq,factor=factor)
  print('AWQ',np.exp(loss[:,48:192].mean(1)),flush=True)
 assert np.isfinite(x).all()
 np.save('awstate.npy',x)
 for t in parts(l):os.remove(path(t))
 Path(f'awdone{l}').touch();print(l,float(np.max(abs(x))),flush=True)
