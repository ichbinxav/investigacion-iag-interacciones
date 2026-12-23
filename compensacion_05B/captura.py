"""Fase 1: Hessianas de 4 matrices con activaciones del modelo original. Ventanas cal 0-127 -> H; 128-159 -> H reservada."""
import sys,time;sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib')
import torch,numpy as np,modelo as M;torch.set_num_threads(3)
dev=sys.argv[1] if len(sys.argv)>1 else 'cpu'
Q={(0,'self_attn.o_proj'),(6,'mlp.up_proj'),(12,'self_attn.q_proj'),(12,'mlp.down_proj')}
ids=M.ids_de('cal',160,512);p=M.Pesos();c=M.Cabeza(p);x=c.entra(ids[:,:-1]).clone();del c
def guarda(i,m,f,n):
 if (i,m) not in Q:return
 for nom,a,b in(('cal',0,128),('res',128,160)):
  H=torch.zeros(n,n,device=dev)
  for j in range(a,b,8):M.gram(f(j),H)
  np.save(f'/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/capt/{i}_{m}_{nom}.npy',(H/((b-a)*512)).cpu().numpy())
 print('guardada',i,m,flush=True)
for i in range(13):
 t=time.time();w={k:v.to(dev) for k,v in p.capa(i).items()};G=lambda j:x[j:j+8].to(dev)
 guarda(i,'self_attn.q_proj',lambda j:M.e_qkv(G(j),w),M.D);guarda(i,'self_attn.o_proj',lambda j:M.e_o(M.e_qkv(G(j),w),w),M.D)
 for j in range(0,160,8):y=G(j);x[j:j+8]=M.s_o(y,M.e_o(M.e_qkv(y,w),w),w).cpu()
 guarda(i,'mlp.up_proj',lambda j:M.e_mlp(G(j),w),M.D);guarda(i,'mlp.down_proj',lambda j:M.e_down(M.e_mlp(G(j),w),w),4864)
 if i==12:break
 for j in range(0,160,8):y=G(j);x[j:j+8]=M.s_down(y,M.e_down(M.e_mlp(y,w),w),w).cpu()
 print(i,round(time.time()-t,1),flush=True)
