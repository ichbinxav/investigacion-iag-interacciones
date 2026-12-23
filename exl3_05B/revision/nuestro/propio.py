"""Paso hacia delante propio de Qwen2.5-0.5B en CPU (float32), sin usar modelo.py ni ligero.py salvo para leer el archivo de pesos."""
import sys,json,struct,numpy as np,torch,torch.nn.functional as F
torch.set_num_threads(3);torch.set_grad_enabled(False)
RUTA='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors'
_f=open(RUTA,'rb');_n=struct.unpack('<Q',_f.read(8))[0];_h=json.loads(_f.read(_n));_m=np.memmap(RUTA,'u1','r')
def T(k):
 e=_h[k];a,z=e['data_offsets'];b=np.array(_m[8+_n+a:8+_n+z]);assert e['dtype']=='BF16',e['dtype'];return torch.from_numpy(b.view('i2').reshape(e['shape'])).view(torch.bfloat16).float()
def capa(i):
 p=f'model.layers.{i}.';return {k:T(p+k) for k in('self_attn.q_proj.weight','self_attn.k_proj.weight','self_attn.v_proj.weight','self_attn.o_proj.weight','self_attn.q_proj.bias','self_attn.k_proj.bias','self_attn.v_proj.bias','mlp.gate_proj.weight','mlp.up_proj.weight','mlp.down_proj.weight','input_layernorm.weight','post_attention_layernorm.weight')}
def norma(x,g):return x/torch.sqrt((x*x).mean(-1,keepdim=True)+1e-6)*g
_inv=1/(1e6**(np.arange(0,64,2)/64))
def gira(x):
 a=torch.from_numpy(np.outer(np.arange(x.shape[2]),_inv)).float();c,s=a.cos(),a.sin();u,v=x[...,:32],x[...,32:];return torch.cat([u*c-v*s,v*c+u*s],-1)
def ent_o(h,w):
 B,L,_=h.shape;f=lambda n,H:(h@w[f'self_attn.{n}_proj.weight'].T+w[f'self_attn.{n}_proj.bias']).view(B,L,H,64).transpose(1,2)
 q,k,v=gira(f('q',14)),gira(f('k',2)),f('v',2);k=k[:,torch.arange(14)//7];v=v[:,torch.arange(14)//7]
 return F.scaled_dot_product_attention(q,k,v,is_causal=True).transpose(1,2).reshape(B,L,896)
def ent_down(h,w):return F.silu(h@w['mlp.gate_proj.weight'].T)*(h@w['mlp.up_proj.weight'].T)
