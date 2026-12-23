"""Qwen2.5-0.5B por etapas, en float32: entrada qkv -> o -> gate/up -> down, para calibrar cada matriz con lo ya cuantizado."""
import sys,json,pathlib,hashlib,numpy as np,torch,torch.nn.functional as F
sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/codec')
import weights
CAM=pathlib.Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign')
torch.set_grad_enabled(False)
CFG=json.load(open(CAM/'model/config.json'));NL=CFG['num_hidden_layers'];D=CFG['hidden_size'];NH=CFG['num_attention_heads'];NK=CFG['num_key_value_heads'];HD=D//NH;EPS=CFG['rms_norm_eps']
MATS=['self_attn.q_proj','self_attn.k_proj','self_attn.v_proj','self_attn.o_proj','mlp.gate_proj','mlp.up_proj','mlp.down_proj']
class Pesos:
 "Fuente de pesos: base, gptq o awq. Los tensores no cuantizados salen del MISMO archivo (AWQ reescala normas)."
 def __init__(s,cual='base'):s.cual=cual;s.st=weights.ST({'base':weights.BASE,'gptq':weights.GPTQ,'awq':weights.AWQ}[cual])
 def mat(s,n):
  if s.cual=='base':return np.ascontiguousarray(s.st.get(n+'.weight'),'f')
  return np.ascontiguousarray((weights.gptq_weight if s.cual=='gptq' else weights.awq_weight)(s.st,n),'f')
 def crudo(s,n):return torch.from_numpy(np.array(s.st.get(n),'f'))
 def capa(s,i,mats=True):
  p=f'model.layers.{i}.';d={}
  for m in MATS:
   if mats:d[m]=torch.from_numpy(s.mat(p+m))
   if m[10:11] in 'qkv' and m.startswith('self'):d[m+'.b']=s.crudo(p+m+'.bias')
  d['n1']=s.crudo(p+'input_layernorm.weight');d['n2']=s.crudo(p+'post_attention_layernorm.weight');return d
def rms(x,w):return x*torch.rsqrt(x.pow(2).mean(-1,keepdim=True)+EPS)*w
_rot={}
def rope(T,dev):
 if (T,dev) not in _rot:
  f=1/(CFG['rope_theta']**(torch.arange(0,HD,2).float()/HD));t=torch.outer(torch.arange(T).float(),f);t=torch.cat([t,t],-1);_rot[T,dev]=(t.cos().to(dev),t.sin().to(dev))
 return _rot[T,dev]
def _r(x,c,s):h=x.shape[-1]//2;return x*c+torch.cat([-x[...,h:],x[...,:h]],-1)*s
def e_qkv(x,w):return rms(x,w['n1'])
def e_o(h,w):
 B,T,_=h.shape;c,s=rope(T,str(h.device));f=lambda k,n:F.linear(h,w[f'self_attn.{k}_proj'],w[f'self_attn.{k}_proj.b']).view(B,T,n,HD).transpose(1,2)
 q,k,v=_r(f('q',NH),c,s),_r(f('k',NK),c,s),f('v',NK);k=k.repeat_interleave(NH//NK,1);v=v.repeat_interleave(NH//NK,1)
 return F.scaled_dot_product_attention(q,k,v,is_causal=True).transpose(1,2).reshape(B,T,D)
def s_o(x,a,w):return x+F.linear(a,w['self_attn.o_proj'])
def e_mlp(x,w):return rms(x,w['n2'])
def e_down(h,w):return F.silu(F.linear(h,w['mlp.gate_proj']))*F.linear(h,w['mlp.up_proj'])
def s_down(x,z,w):return x+F.linear(z,w['mlp.down_proj'])
def paso(x,w):x=s_o(x,e_o(e_qkv(x,w),w),w);return s_down(x,e_down(e_mlp(x,w),w),w)
def ids_de(split,n,L,todo=False):
 "Misma construccion que intercambio.py: '\\n\\n'.join de documentos, ventanas de L+1."
 from transformers import AutoTokenizer
 tok=AutoTokenizer.from_pretrained(str(CAM/'model'),local_files_only=True);t=[]
 for l in open(CAM/'data'/(split+'.jsonl')):
  if l.strip():
   t.append(json.loads(l)['text'])
   if not todo and len(t)%64==0 and len(t)>0:
    if sum(map(len,t[-64:]))and sum(map(len,t))>n*(L+1)*3:
     i=tok('\n\n'.join(t),add_special_tokens=False)['input_ids']
     if len(i)>n*(L+1)+2048:break
 else:i=tok('\n\n'.join(t),add_special_tokens=False)['input_ids']
 k=len(i)//(L+1) if todo else n;return np.array(i[:k*(L+1)],np.int64).reshape(k,L+1)
class Cabeza:
 def __init__(s,p,dev='cpu'):s.E=torch.from_numpy(np.array(p.st.get('model.embed_tokens.weight'),'f')).to(dev);s.n=p.crudo('model.norm.weight').to(dev)
 def entra(s,ids):return F.embedding(torch.as_tensor(ids).to(s.E.device),s.E)
 def nll(s,x,y):  # x (B,T,D) -> perdida media por ventana
  y=torch.as_tensor(y).to(x.device);return np.array([float(F.cross_entropy(rms(a,s.n)@s.E.T,b)) for a,b in zip(x,y)])
def gram(x,H,lote=16384):
 x=x.reshape(-1,x.shape[-1])
 for i in range(0,len(x),lote):y=x[i:i+lote];H.addmm_(y.T,y)
