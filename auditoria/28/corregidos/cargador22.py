"""Lector de model.wl22: rehace los pesos BF16 solo con el contenedor (config.json va dentro).
Comprueba registros duplicados, sobrantes, que faltan y longitudes. No usa los pesos originales."""
import json,struct,io,numpy as np,torch
def registros(ruta):
 d={}
 with open(ruta,'rb') as f:
  while True:
   h=f.read(4)
   if not h:return d
   if len(h)<4:raise ValueError('cabecera cortada')
   n=f.read(struct.unpack('<I',h)[0]).decode();L=struct.unpack('<Q',f.read(8))[0];b=f.read(L)
   if len(b)!=L:raise ValueError('registro cortado: '+n)
   if n in d:raise ValueError('registro repetido: '+n)
   d[n]=b
def carga(ruta,decode):
 from transformers import AutoConfig,AutoModelForCausalLM
 d=registros(ruta);fmt=json.loads(d.pop('format'));assert fmt['format']=='WL22-1' and fmt['group']==128 and fmt['seed']==19
 assets={k:d.pop(k) for k in list(d) if k.startswith('asset:')};cj=json.loads(assets['asset:config.json'])
 cfg=AutoConfig.for_model(cj.pop('model_type'),**cj)
 with torch.device('meta'):m=AutoModelForCausalLM.from_config(cfg)
 T=fmt['tile'];trellis=bool(fmt['mask']&1);sd={}
 for n,p in m.named_parameters():
  if 'raw:'+n in d:
   sd[n]=torch.frombuffer(bytearray(d.pop('raw:'+n)),dtype=torch.bfloat16).reshape(p.shape).clone();continue
  R,C=p.shape;sc=np.frombuffer(d.pop('scale:'+n),'<f2').astype('f') if 'scale:'+n in d else np.ones(C,'f');w=torch.empty(R,C,dtype=torch.bfloat16)
  for i in range(0,R,T):
   r=min(T,R-i);b=d.pop(f'weight:{n}:{i}');k=b[0];o=np.frombuffer(b,'u1',offset=1).reshape(r*C//128,16*k+2)
   w[i:i+r]=torch.from_numpy(np.asarray(decode(o,k,trellis),dtype='f').reshape(r,C)/sc)
  z=d.pop('residual:'+n,None)
  if z is not None:
   u=np.frombuffer(z,'<f2');rk=len(u)//(R+C);U=torch.from_numpy(u[:R*rk].reshape(R,rk).copy());V=torch.from_numpy(u[R*rk:].reshape(rk,C).copy());w=(w.float()+U.float()@V.float()).to(torch.bfloat16)
  sd[n]=w
 if d:raise ValueError('registros sin usar: '+str(list(d)[:3]))
 m=m.to_empty(device='cpu');falta=m.load_state_dict(sd,strict=False)
 return m,sd,falta
def decode_exacto(o,b,trellis=True):
 """Igual que codec.decode, pero con las sumas del Hadamard en el mismo orden que codec.cpp (float32)."""
 from codec import table,COSET,SIGN
 o=np.ascontiguousarray(o);s=o[:,:2].copy().view('<f2').astype('f');c=np.unpackbits(o[:,2:],axis=1,bitorder='little').reshape(-1,128,b)@(2**np.arange(b))
 if not trellis:return ((c-(2**b-1)/2).astype('f')*s).astype('f')
 v=c&1;p=np.pad(v,((0,0),(2,0)));a=table(b)[(c//2)*4+COSET[p[:,:128]*2+p[:,1:129],v]]*s;k=1
 while k<128:
  a=a.reshape(len(a),-1,2,k);a=np.stack([a[:,:,0]+a[:,:,1],a[:,:,0]-a[:,:,1]],2).reshape(len(a),128);k*=2
 return a*(SIGN/np.float32(128))
