"""Frozen Pythia decoder, exact VJP of each block, with streamed weight decode."""
import numpy as np
from scipy.special import erf, softmax, logsumexp
from model import Model
import gc,ctypes
from time import time
def trim():
 gc.collect();ctypes.CDLL(None).malloc_trim(0)
def ln(x,w,b,eps=1e-5):
 c=x-x.mean(-1,keepdims=True);s=1/np.sqrt((c*c).mean(-1,keepdims=True)+np.float32(eps))
 t=c*s;return t*w+b,(t,s,w)
def lnb(g,c):
 t,s,w=c;d=g*w
 return s*(d-d.mean(-1,keepdims=True)-t*(d*t).mean(-1,keepdims=True))
def rot(x,cs,sn):
 half=cs.shape[-1]//2;u=x[...,:2*half]
 return np.concatenate([u*cs+np.concatenate([-u[...,half:],u[...,:half]],-1)*sn,x[...,2*half:]],-1)
def attention(q,k,v,cs,sn):
 q=rot(q,cs,sn);k=rot(k,cs,sn)
 d=np.float32(q.shape[-1]**-.5)
 a=q@k.swapaxes(-1,-2)*d
 ix=np.triu_indices(a.shape[-1],1);a[:,:,ix[0],ix[1]]=-np.inf
 a=softmax(a,axis=-1)
 y=a@v
 return y,(q,k,v,a,d,cs,sn)
def attention_b(dy,c):
 q,k,v,a,d,cs,sn=c
 dv=a.swapaxes(-1,-2)@dy;da=dy@v.swapaxes(-1,-2)
 ds=a*(da-(da*a).sum(-1,keepdims=True))
 dq=(ds@k)*d;dk=(ds.swapaxes(-1,-2)@q)*d
 return rot(dq,cs,-sn),rot(dk,cs,-sn),dv
def embed(m,ids):
 B,T=ids.shape[0],ids.shape[1]-1;inp=m.mapping[ids[:,:-1]] if hasattr(m,'mapping') else ids[:,:-1]
 x=np.empty((B,T,m.dim),'f')
 for i,w in m.stream('gpt_neox.embed_in.weight'):
  mask=(inp>=i)&(inp<i+len(w));x[mask]=w[inp[mask]-i]
 return x
class Pythia:
 def __init__(self,num,tag):
  self.m=Model(num,tag);self.d=self.m.dim;self.L=self.m.layers;self.V=50304;self.n=self.m.total;self.size=self.m.bytes
  self.mapping=self.m.mapping if hasattr(self.m,'mapping') else np.arange(self.V)
 def embed(self,ids):return embed(self.m,ids)
 def head(self):yield from self.m.stream('embed_out.weight')
 def final(self,x):return ln(x,self.m.weight('gpt_neox.final_layer_norm.weight'),self.m.weight('gpt_neox.final_layer_norm.bias'))
 def final_b(self,g,c):return lnb(g,c)
 def block(self,x,i,save=False):
  m=self.m;B,T,D=x.shape;H=m.heads;hd=D//H;half=hd//8
  arg=np.arange(T)[:,None]*10000**(-np.arange(half)/half);arg=np.tile(arg,(1,2)).astype('f')
  cs=np.cos(arg);sn=np.sin(arg)
  key=f'gpt_neox.layers.{i}.'
  def W(k):return m.weight(key+k+'.weight')
  def b(k):return m.weight(key+k+'.bias')
  a,ac=ln(x,W('input_layernorm'),b('input_layernorm'))
  wq=W('attention.query_key_value');q,k,v=(a@wq.T+b('attention.query_key_value')).reshape(B,T,H,3,hd).transpose(3,0,2,1,4)
  y,att=attention(q,k,v,cs,sn);y=y.transpose(0,2,1,3).reshape(B,T,D)
  if not save:del wq,q,k,v,att,a
  wo=W('attention.dense');o=y@wo.T+b('attention.dense')
  if not save:del wo,y
  z,zc=ln(x,W('post_attention_layernorm'),b('post_attention_layernorm'))
  wh=W('mlp.dense_h_to_4h');u=z@wh.T+b('mlp.dense_h_to_4h')
  if not save:del wh,z
  g=.5*(1+erf(u/np.float32(2**.5)))
  if not save:u*=g;del g;wd=W('mlp.dense_4h_to_h');out=x+o+u@wd.T+b('mlp.dense_4h_to_h');return out
  wd=W('mlp.dense_4h_to_h');out=x+o+(u*g)@wd.T+b('mlp.dense_4h_to_h')
  if save:return out,(ac,zc,wq,wo,wh,wd,u,g,att)
  return out
 def backward(self,g,c):
  ac,zc,wq,wo,wh,wd,u,f,att=c
  B,T,D=g.shape;H=self.m.heads;hd=D//H
  dy=(g@wo).reshape(B,T,H,hd).transpose(0,2,1,3)
  dq,dk,dv=attention_b(dy,att)
  d=np.stack((dq,dk,dv),axis=3).transpose(0,2,1,3,4).reshape(B,T,3*D)
  da=lnb(d@wq,ac)
  du=(g@wd)*(f+u*np.exp(-.5*u*u)*np.float32(.3989422804014327))
  dz=lnb(du@wh,zc)
  return g+da+dz
def objective(s,h,ids,teacher=None,th=None,grad=False):
 """Exact NLL or KL p||q, with streamed normalizers and head VJP. Teacher weights ordered by original ID."""
 y=s.mapping[ids[:,1:].ravel()]
 x=h.reshape(-1,s.d);N=len(x)
 ds=np.full(N,-np.inf);truth=np.zeros(N);best=ds.copy();pred=np.zeros(N,int)
 if teacher is not None:
  xt=th.reshape(-1,teacher.shape[1]);dt=np.full(N,-np.inf)
  # cache teacher rows in student order using caller's predecoded matrix
  for i in range(0,s.V,1024):
   a=xt@teacher[i:i+1024].astype('f').T;dt=np.logaddexp(dt,logsumexp(a,1))
 for i,w in s.head():
  z=x@w.T;ds=np.logaddexp(ds,logsumexp(z,1))
  sel=(y>=i)&(y<i+len(w));truth[sel]=z[sel,y[sel]-i];mx=z.max(1);pred=np.where(mx>best,z.argmax(1)+i,pred);best=np.maximum(best,mx)
 losses=(ds-truth).reshape(ids.shape[0],-1)
 if not grad:return losses,(pred==y).reshape(ids.shape[0],-1)
 dx=np.zeros_like(x);kl=np.zeros(N)
 for i,w in s.head():
  zz=x@w.T;q=np.exp(zz-ds[:,None]).astype('f')
  if teacher is not None:
   a=xt@teacher[i:i+len(w)].astype('f').T
   p=np.exp(a-dt[:,None]).astype('f')
   kl+=np.sum(p*(a-dt[:,None]-zz+ds[:,None]),axis=1);q-=p
  else:
   sel=(y>=i)&(y<i+len(w));q[sel,y[sel]-i]-=1
  dx+=q@w
 return float(kl.mean() if teacher is not None else losses.mean()),dx.reshape(h.shape),losses
