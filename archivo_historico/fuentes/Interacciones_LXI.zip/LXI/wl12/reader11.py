"""Portable decoder, float32 CPU. Supply one exported candidate, never the coefficient bank."""
import numpy as np,struct,json,os
from pathlib import Path
import e8
from gemm11 import dot
from model import bf,attention,norm,expit
D,V=3584,152064
def decode(f):
 d,m=struct.unpack('<II',f.read(8))
 order=np.frombuffer(f.read(d*2),'<u2').reshape(-1,512)
 assert np.array_equal(np.sort(order.ravel()),np.arange(d))
 y=np.empty((d,m),'f')
 for ix in order:
  n=struct.unpack('<I',f.read(4))[0]
  y[ix]=e8.recover(f.read(n),(m,512)).T
 assert not f.read(1)
 return y
def read_array(directory,k):
 with (directory/(k+'.e8')).open('rb') as f:return decode(f)
def read_tiny(directory,l):
 with np.load(directory/f's{l}.npz') as z:return {k:bf(z[k]) for k in z.files}
def block(x,l,t,tw,cfg,get):
 k=f'model.layers.{l}.'
 a=norm(x,tw[k+'input_layernorm.weight'],1e-6)
 def lin(p):
  key=k+'self_attn.'+p+'_proj'
  return dot(a,get(key))+tw[key+'.bias']
 q,h,v=[lin(p) for p in 'qkv'];del a
 y=attention(q,h,v,cfg,len(x)//t,t)
 del q,h,v
 x+=dot(y,get(k+'self_attn.o_proj'))
 del y
 a=norm(x,tw[k+'post_attention_layernorm.weight'],1e-6)
 g=dot(a,get(k+'mlp.gate_proj'))
 w=get(k+'mlp.up_proj')
 for i in range(0,len(g),1024):
  s=slice(i,i+1024);g[s]*=expit(g[s]);g[s]*=dot(a[s],w)
 del a,w
 x+=dot(g,get(k+'mlp.down_proj'))
 return x
def input_rows(directory,tokens):
 c=tokens.ravel()
 x=np.empty((len(c),D),'f')
 assert np.all((c>=0)&(c<V))
 for j in np.unique(c//8192):
  sel=np.where(c//8192==j)[0]
  x[sel]=e8.recover((directory/f'E{j}.e8').read_bytes(),(min(V-8192*j,8192),D))[c[sel]%8192]
 return x
def sample(directory,tok):
 cfg=json.load(open(directory/'config.json'));x=input_rows(directory,tok)
 for l in range(28):
  tw=read_tiny(directory,l)
  x=block(x,l,tok.shape[1],tw,cfg,lambda k:read_array(directory,k))
 return norm(x,tw['model.norm.weight'],1e-6)
def logits(directory,u):
 for j in range(19):
  h=e8.recover((directory/f'H{j}.e8').read_bytes(),(min(V-8192*j,8192),D))
  yield u@h.T
if __name__=='__main__':
 import sys
 from tokenizers import Tokenizer
 p=Path(sys.argv[1]);tk=Tokenizer.from_file(str(p/'tokenizer.json'))
 ids=tk.encode(sys.argv[2],add_special_tokens=False).ids
 x=sample(p,np.array([ids]))
 print(tk.decode([int(np.argmax(np.hstack(list(logits(p,x[-1:])))))]))
