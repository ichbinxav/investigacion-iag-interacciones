"""Antes (FP16 por grupo) y despues (escala corta) en las mismas filas. argv: modo capa matriz bits nfilas brazos(kb:paso,...)
modo pond: capa 0, compensado con Hessiana de calibracion (25 filas de ids_cal) y puntuado con las 64 ventanas de ensayo (nunca el examen). modo simple: sin compensar, cualquier capa.
Los bytes se cuentan sobre la matriz entera (m x n), no sobre las filas medidas."""
import sys,time,pathlib;T0=time.time();sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));from escala_corta import *
modo,capa,mt,b,nf=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);br=[(int(x.split(':')[0]),float(x.split(':')[1])) for x in sys.argv[6].split(',')]
N={'q':'self_attn.q_proj','k':'self_attn.k_proj','v':'self_attn.v_proj','o':'self_attn.o_proj','g':'mlp.gate_proj','u':'mlp.up_proj','d':'mlp.down_proj'}[mt];pre=f'model.layers.{capa}.'
W=peso(pre+N+'.weight');m,n=W.shape;W=np.ascontiguousarray(W[np.linspace(0,m-1,min(nf,m)).astype(int)])
def hessiana(ids):
 assert capa==0 and mt!='d';import torch,torch.nn.functional as F;torch.set_num_threads(1);torch.set_grad_enabled(False);E=crudo('model.embed_tokens.weight');t=lambda k:torch.from_numpy(peso(pre+k));nor=lambda x,g:x/torch.sqrt((x*x).mean(-1,keepdim=True)+1e-6)*g
 H=torch.zeros(896,896);g1=t('input_layernorm.weight')
 if mt not in'qkv':P={k:(t(f'self_attn.{k}_proj.weight'),t(f'self_attn.{k}_proj.bias')) for k in'qkv'};Wo=t('self_attn.o_proj.weight');g2=t('post_attention_layernorm.weight');L=ids.shape[1];an=torch.outer(torch.arange(L).float(),1/(1e6**(torch.arange(0,64,2).float()/64)));co,se=an.cos(),an.sin()
 gi=lambda x:torch.cat([x[...,:32]*co-x[...,32:]*se,x[...,32:]*co+x[...,:32]*se],-1)
 for a in range(0,len(ids),5):
  x=torch.from_numpy(bf(E[ids[a:a+5]]));h=nor(x,g1)
  if mt not in'qkv':
   B=len(x);f=lambda k,c:F.linear(h,*P[k]).view(B,L,c,64).transpose(1,2);q,k,v=gi(f('q',14)),gi(f('k',2)),f('v',2);k,v=k.repeat_interleave(7,1),v.repeat_interleave(7,1);h=F.scaled_dot_product_attention(q,k,v,is_causal=True).transpose(1,2).reshape(B,L,896)
   if mt!='o':h=nor(x+h@Wo.T,g2)
  h=h.reshape(-1,896);H.addmm_(h.T,h)
 return (H/ids.size).numpy()
ud=None
if modo=='pond':Hc=hessiana(np.load(R/'exl3_05B/ids_cal.npy')[5::10].astype('i8'));He=hessiana(np.load(R/'exl3_05B/ids_ensayo.npy')[:,:256].astype('i8'));ud=prepara(Hc)
G=n//128;f0=None
for kb,ps in[(16,0)]+br:
 Y,B=cuantiza(W,b,ud,kb,ps);v=np.array([simple(W,Y)]+([comp.error(W,Y,Hc),comp.error(W,Y,He)] if ud else []));mm=len(W)
 esp=mm*G*(16*b+2) if kb==16 else 8+2*mm+2*G+(mm*G*kb+7)//8+mm*G*16*b;assert len(B)==esp
 by=m*G*(16*b+2) if kb==16 else 8+2*m+2*G+(m*G*kb+7)//8+m*G*16*b
 if kb==16:f0,b0=v,by
 ah=8*(b0-by)/(m*n);z=v/f0
 print(json.dumps(dict(modo=modo,capa=capa,mat=mt,b=b,filas=mm,kb=kb,paso=ps,bytes=by,bits_menos=round(ah,4),error=[float('%.5g'%x) for x in v],razon=[round(float(x),4) for x in z],igual_tamano=[round(float(x*3.912**-ah),4) for x in z],s=round(time.time()-T0,1))),flush=True)
