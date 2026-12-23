import os,time,json,gc,ctypes
import numpy as np
from model import attention,norm,metrics,expit
from codec import Reader
from experiment import MixRead
from factors import factor
from pathlib import Path
import re
def block(m,x,i,shape):
 cfg=m.cfg;eps=cfg['rms_norm_eps'];s=f'model.layers.{i}.'
 w=norm(x,m.get(s+'input_layernorm.weight'),eps)
 a=attention(*m.linear(s+'self_attn.',['q_proj','k_proj','v_proj'],w),cfg,*shape)
 x=x+m.linear(s+'self_attn.',['o_proj'],a)[0]
 w=norm(x,m.get(s+'post_attention_layernorm.weight'),eps)
 gate,up=m.linear(s+'mlp.',['gate_proj','up_proj'],w);gate*=expit(gate);gate*=up
 return x+m.linear(s+'mlp.',['down_proj'],gate)[0]
class FB(Reader):
 def emb(self,rows):
  if isinstance(rows,slice):
   a=rows.start; start=a//8192*8192
   if getattr(self,'last',-1)!=start:self.last=start;self.buf=self.get('emb'+str(start))
   return self.buf[a-start:rows.stop-start]
  out=np.empty((len(rows),self.cfg['hidden_size']),'f')
  for start in np.unique(rows//8192*8192):
   a=rows//8192*8192==start;out[a]=self.get('emb'+str(start))[rows[a]-start]
  return out
def main():
 t=time.time();s=MixRead('.','mix');p=FB('.','fb')
 cal=np.load('cal.npy')[:12,:65];dev=np.load('dev.npy')[::2,:65];test=np.load('test.npy')[1::4,96:161]
 ids=np.vstack([cal,dev,test]);nc,nd=len(cal)*64,len(dev)*64
 inp=ids[:,:-1].copy();tp=p.emb(inp.ravel());sq=s.emb(inp.ravel());base=sq[nc:].copy()
 corr={};c=[]
 print('start',s.params,os.path.getsize('mix.e8'),len(cal),len(dev),len(test),flush=True)
 for i in range(s.cfg['num_hidden_layers']):
  tp=block(p,tp,i,inp.shape);sq=block(s,sq,i,inp.shape);base=block(s,base,i,(len(dev)+len(test),64))
  sq,res=factor(sq,tp,nc,nd,64,i)
  if res[1] is not None:
   for j,a in enumerate(res[1]):corr[f'{i}_{j}']=a
  c.append([i,res[2],res[3],res[0]])
  if i%3==2:print('layer',i+1,round(time.time()-t,1),res[2],res[3],flush=True)
  gc.collect();ctypes.CDLL(None).malloc_trim(0)
 # metrics() expects 65 hidden states for 65 tokens, append unused final dummy hidden for each sequence
 def vals(m,h,part):
  h=norm(h,m.get('model.norm.weight'),m.cfg['rms_norm_eps']).reshape(len(part),64,-1)
  h=np.concatenate([h,np.zeros_like(h[:,:1])],1)
  r=metrics(m,part,h.reshape(-1,h.shape[-1]));gc.collect();ctypes.CDLL(None).malloc_trim(0);return r
 np.savez('q_layers.npz',**corr);np.savez('q_samples.npz',ids=ids)
 out={}
 for name,m,h in [('ref',p,tp[nc:]),('base',s,base),('layer',s,sq[nc:])]:
  v=vals(m,h,ids[len(cal):]);out[name]=v
  print(name,np.exp(np.mean(np.asarray(v['samples'])[len(dev):,0])),flush=True)
 np.savez('q_layers.npz',**corr);np.savez('q_samples.npz',ids=ids)
 out.update(params=s.params,basebytes=os.path.getsize('mix.e8'),refbytes=os.path.getsize('fb.e8'),layerbytes=os.path.getsize('q_layers.npz'),cal=len(cal),dev=len(dev),test=len(test),choices=c)
 json.dump(out,open('q_result.json','w'));print('rate',8*(out['basebytes']+out['layerbytes'])/s.params,flush=True)
if __name__=='__main__':main()
