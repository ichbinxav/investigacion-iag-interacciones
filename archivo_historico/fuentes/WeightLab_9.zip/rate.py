"""Global adjoint sensitivity for actual discrete matrix precision exchanges (strict total rate)."""
import os,json,time
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from pcore import Pythia,objective,attention_b,lnb,trim
from globalfit import evaluate_many
from model import Model
from pack import unpack
from e8 import matrix
def main():
 t=time.time();s=Pythia(1000,'mix');p=Pythia(1000,'ref');raw=p.m
 z=np.load('1000_mix_states128.npz');ids=z['ids'];cal=ids[8:12];dev=ids[12:16];hp=z['hp'].reshape(-1,64,s.d)[8:12]
 refhead=np.empty((s.V,s.d),'f2')
 for i,w in p.head():refhead[s.mapping[i:i+len(w)]]=w.astype('f2')
 x=s.embed(cal);states=[]
 for l in range(s.L):states.append(x);x=s.block(x,l)
 h,c=s.final(x);loss,dx,_=objective(s,h,cal,refhead,hp,True);dx=s.final_b(dx,c);del refhead;trim()
 print('rate calibration KL',loss,flush=True)
 options=[];low={}
 def examine(key,inp,dout,w0,kind,w1,b=None):
  delta=inp@(w1-w0).T
  ss=(delta*dout).sum(-1).mean(1)
  size0=sum(e[3] for e in s.m.idx[key])
  size1=sum(e[3] for e in p.m.idx[key]) if kind=='high' else len(b)
  options.append(dict(key=key,type=kind,cost=size1-size0,slope=float(ss.mean()),std=float(ss.std()),proxy=float(ss.mean()+.25*ss.std()+.5*np.mean(ss**2))))
  if b is not None:low[key]=b
 for l in reversed(range(s.L)):
  x,c=s.block(states[l],l,True)
  ac,zc,wq,wo,wh,wd,u,f,att=c
  B,T,D=dx.shape;H=s.m.heads;hd=D//H
  dy=(dx@wo).reshape(B,T,H,hd).transpose(0,2,1,3)
  dq,dk,dv=attention_b(dy,att);d=np.stack((dq,dk,dv),axis=3).transpose(0,2,1,3,4).reshape(B,T,3*D)
  du=(dx@wd)*(f+u*np.exp(-.5*u*u)*np.float32(.3989422804014327))
  k=f'gpt_neox.layers.{l}.'
  a=ac[0]*ac[2]+s.m.weight(k+'input_layernorm.bias');z=zc[0]*zc[2]+s.m.weight(k+'post_attention_layernorm.bias')
  y=(att[3]@att[2]).transpose(0,2,1,3).reshape(B,T,D)
  for nm,inp,g,w in ([('attention.query_key_value',a,d,wq),('attention.dense',y,dx,wo),('mlp.dense_h_to_4h',z,du,wh),('mlp.dense_4h_to_h',u*f,dx,wd)] if l in (0,1,5,6,9,10,14,15) else []):
   key=k+nm+'.weight';w1=p.m.weight(key);examine(key,inp,g,w,'high',w1);del w1
   # Only low-rate options on attention output matrices; actual weights are re-encoded from decoded 4-bit reference.
   if nm=='attention.dense':
    W=raw.weight(key);rms=np.sqrt(np.mean(inp*inp,axis=(0,1))).clip(1e-6);scale=np.clip((rms/np.median(rms))**.45,.3,4).astype('f2')
    b,_=matrix(W*scale.astype('f'),None,int(2.05*W.size/8))
    b=b'E'+b[:4]+scale.tobytes()+b[4+2*D:];w1=unpack(W.shape,b)
    examine(key,inp,g,w,'low',w1,b);del W,w1
  dx=s.backward(dx,c);del x,c;trim()
  print('rate adjoint layer',l,'options',len(options),'sec',round(time.time()-t,1),flush=True)
 cap=s.n*5//16-s.size-65536
 def choose(allow_low,metric):
  opts=[q for q in options if allow_low or q['type']=='high'];keys=sorted(set(q['key'] for q in opts));A=np.zeros((len(keys)+1,len(opts)))
  for j,q in enumerate(opts):A[keys.index(q['key']),j]=1;A[-1,j]=q['cost']
  # scipy MILP solves the finite proxy catalog globally under exact integer cost constraint
  res=milp(c=np.array([q[metric] for q in opts]),integrality=np.ones(len(opts)),bounds=Bounds(0,1),constraints=LinearConstraint(A,np.full(len(keys)+1,-np.inf),np.r_[np.ones(len(keys)),cap]),options=dict(time_limit=30))
  assert res.x is not None,res.message
  sel=[q for q,a in zip(opts,res.x) if a>.5];cost=sum(q['cost'] for q in sel)
  assert cost<=cap and len({q['key'] for q in sel})==len(sel)
  return sel,dict(status=res.status,message=res.message,objective=float(res.fun),mip_gap=float(getattr(res,'mip_gap',np.nan)),cost=cost)
 candidates={}
 for name,allow,metric in [('upgrade_only',False,'proxy'),('exchange_risk',True,'proxy'),('exchange_signed',True,'slope')]:
  sel,info=choose(allow,metric);candidates[name]=(sel,info)
  print(name,info,[(q['key'],q['type']) for q in sel],flush=True)
 orig=s.m.stream
 def set_variant(sel):
  mp={q['key']:q['type'] for q in sel}
  def stream(key):
   if mp.get(key)=='high':yield from p.m.stream(key)
   elif mp.get(key)=='low':
    sh=s.m.idx[key][0][1];yield 0,unpack(sh,low[key])
   else:yield from orig(key)
  s.m.stream=stream
 dr={}
 for name,(sel,info) in candidates.items():
  set_variant(sel);dr.update(evaluate_many(s,dev,[(name,None,0.)],1))
 s.m.stream=orig;dr.update(evaluate_many(s,dev,[('base',None,0.)],1))
 best=min(dr,key=lambda k:dr[k]['ppl']);sel,info=candidates[best] if best!='base' else ([],dict(cost=0))
 set_variant(sel);test=np.load('blind.npy')[1::4,:65];parts=[evaluate_many(s,a,[('rate_selected',None,0.)],1)['rate_selected'] for a in np.array_split(test,2)]
 loss1=sum([a['loss'] for a in parts],[]);acc=sum([a['acc'] for a in parts],[]);tr={'rate_selected':dict(ppl=float(np.exp(np.mean(loss1))),loss=loss1,acc=acc)}
 size=s.size+sum(q['cost'] for q in sel)+(65536 if sel else 0)
 for j,q in enumerate(sel):
  if q['type']=='low':open(f'rate_low_{j}.bin','wb').write(low[q['key']])
 out=dict(params=s.n,basebytes=s.size,size_bound=size,selected=best,selection=sel,cal_kl=loss,options=options,candidates={k:dict(selection=v[0],solver=v[1]) for k,v in candidates.items()},dev=dr,test=tr,seconds=time.time()-t)
 json.dump(out,open('rate_result.json','w'));print('done',time.time()-t,best,'rate bound',8*size/s.n,flush=True)
if __name__=='__main__':main()
