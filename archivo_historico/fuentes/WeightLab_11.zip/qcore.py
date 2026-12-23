import os
import numpy as np
from scipy.special import softmax,expit
from codec import Reader
def rms(x,w,eps):
 s=1/np.sqrt((x*x).mean(-1,keepdims=True)+np.float32(eps));t=x*s;return t*w,(t,s,w)
def rmsb(g,c):
 t,s,w=c;d=g*w;return s*(d-t*(d*t).mean(-1,keepdims=True))
def rot(x,cs,sn):
 a,b=np.split(x,2,axis=-1);return np.concatenate([a*cs-b*sn,b*cs+a*sn],-1)
def att(q,k,v,cs,sn,H,G):
 q=rot(q,cs,sn);k=rot(k,cs,sn);B,_,T,D=q.shape
 a=q@np.repeat(k,H//G,axis=1).swapaxes(-1,-2)*np.float32(D**-.5)
 ix=np.triu_indices(T,1);a[:,:,ix[0],ix[1]]=-np.inf;a=softmax(a,-1)
 y=a@np.repeat(v,H//G,axis=1);return y,(q,k,v,a,cs,sn,H,G)
def attb(d,c):
 q,k,v,a,cs,sn,H,G=c;B,_,T,D=q.shape;rep=H//G
 K=np.repeat(k,rep,axis=1);V=np.repeat(v,rep,axis=1)
 dv=(a.swapaxes(-1,-2)@d).reshape(B,G,rep,T,D).sum(2)
 da=d@V.swapaxes(-1,-2);ds=a*(da-(da*a).sum(-1,keepdims=True))
 dq=(ds@K)*np.float32(D**-.5);dk=(ds.swapaxes(-1,-2)@q*np.float32(D**-.5)).reshape(B,G,rep,T,D).sum(2)
 return rot(dq,cs,-sn),rot(dk,cs,-sn),dv
class Qwen:
 def __init__(self):
  self.m=Reader('.','fit');c=self.m.cfg;self.cfg=c;self.d=c['hidden_size'];self.L=c['num_hidden_layers'];self.V=c['vocab_size'];self.H=c['num_attention_heads'];self.G=c['num_key_value_heads'];self.hd=self.d//self.H;self.n=self.m.params;self.size=os.path.getsize('fit.e8');self.mapping=np.arange(self.V);self.eps=c['rms_norm_eps']
 def embed(self,ids):return self.m.emb(ids[:,:-1].ravel()).reshape(len(ids),ids.shape[1]-1,self.d)
 def head(self):
  for i in range(0,self.V,2048):yield i,self.m.get('emb'+str(i))
 def final(self,x):return rms(x,self.m.get('model.norm.weight'),self.eps)
 def final_b(self,g,c):return rmsb(g,c)
 def block(self,x,i,save=False):
  m=self.m;B,T,D=x.shape;H,G,hd=self.H,self.G,self.hd;k=f'model.layers.{i}.'
  f=self.cfg['rope_theta']**(-np.arange(0,hd,2,dtype='f')/hd)
  arg=np.arange(T,dtype='f')[:,None]*f;cs=np.cos(arg);sn=np.sin(arg)
  def W(name):return m.get(k+name+'.weight')
  def b(name):return m.get(k+name+'.bias')
  a,ac=rms(x,W('input_layernorm'),self.eps)
  wq=W('self_attn.q_proj');wk=W('self_attn.k_proj');wv=W('self_attn.v_proj')
  q=(a@wq.T+b('self_attn.q_proj')).reshape(B,T,H,hd).transpose(0,2,1,3)
  kk=(a@wk.T+b('self_attn.k_proj')).reshape(B,T,G,hd).transpose(0,2,1,3)
  v=(a@wv.T+b('self_attn.v_proj')).reshape(B,T,G,hd).transpose(0,2,1,3)
  y,atc=att(q,kk,v,cs,sn,H,G);y=y.transpose(0,2,1,3).reshape(B,T,D)
  if not save:del wq,wk,wv,a,atc
  wo=W('self_attn.o_proj');x1=x+y@wo.T;del y,q,kk,v
  if not save:del wo
  a,mc=rms(x1,W('post_attention_layernorm'),self.eps)
  wg=W('mlp.gate_proj');u=a@wg.T
  if not save:del wg
  wu=W('mlp.up_proj');v=a@wu.T
  if not save:del wu,a
  sig=expit(u)
  if not save:
   u*=sig;u*=v;del sig,v
   wd=W('mlp.down_proj');return x1+u@wd.T
  wd=W('mlp.down_proj');y=x1+((u*sig)*v)@wd.T
  if save:return y,(ac,mc,atc,wq,wk,wv,wo,wg,wu,wd,u,v,sig)
  return y
 def backward(self,g,c):
  ac,mc,atc,wq,wk,wv,wo,wg,wu,wd,u,v,sig=c
  B,T,D=g.shape;H,G,hd=self.H,self.G,self.hd
  z=g@wd;du=z*v*(sig+u*sig*(1-sig));dv=z*u*sig
  ga=rmsb(du@wg+dv@wu,mc);r=g+ga
  d=(r@wo).reshape(B,T,H,hd).transpose(0,2,1,3);q,k,v=attb(d,atc)
  a=q.transpose(0,2,1,3).reshape(B,T,H*hd)@wq+k.transpose(0,2,1,3).reshape(B,T,G*hd)@wk+v.transpose(0,2,1,3).reshape(B,T,G*hd)@wv
  return r+rmsb(a,ac)
