# independent: own safetensors reader, own GPTQ/AWQ unpacking, transformers' Qwen2DecoderLayer, float32 CPU, layer at a time
import sys,json,struct,time,resource,os
os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1'
import numpy as np,torch
torch.set_num_threads(3);torch.set_grad_enabled(False)
from transformers import Qwen2Config
from transformers.models.qwen2.modeling_qwen2 import Qwen2DecoderLayer,Qwen2RotaryEmbedding,Qwen2RMSNorm
C='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/'
A="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/textos_nuevos/"
which=sys.argv[1];nex=int(sys.argv[2]);nno=int(sys.argv[3]);seed=int(sys.argv[4])
path={'orig':C+'model/','gptq_of':C+'controles/gptq/','awq_of':C+'controles/awq/'}[which]
f=open(path+'model.safetensors','rb');n=struct.unpack('<Q',f.read(8))[0];H=json.loads(f.read(n));off=8+n
def raw(k):
  a,b=H[k]['data_offsets'];f.seek(off+a);x=np.frombuffer(f.read(b-a),{'BF16':'<u2','F16':'<f2','I32':'<u4','F32':'<f4'}[H[k]['dtype']]).reshape(H[k]['shape']);return x,H[k]['dtype']
def fl(k):
  x,d=raw(k)
  return torch.from_numpy((x.astype(np.uint32)<<16).view(np.float32).copy() if d=='BF16' else x.astype(np.float32))
def nib(x):return np.stack([(x>>(4*i))&15 for i in range(8)],-1).astype(np.int16)
def weight(nm):
  if which=='orig':return fl(nm+'.weight')
  q=nib(raw(nm+'.qweight')[0]);z=nib(raw(nm+'.qzeros')[0]);s=raw(nm+'.scales')[0].astype(np.float32)
  if which=='gptq_of':
    gi=raw(nm+'.g_idx')[0].astype(int);assert (gi==np.arange(len(gi))//128).all()
    q=q.transpose(0,2,1).reshape(-1,q.shape[1]);z=z.reshape(z.shape[0],-1)+1
  else:
    order=[0,2,4,6,1,3,5,7];Q=np.empty_like(q);Z=np.empty_like(z)
    for i,c in enumerate(order):Q[...,c]=q[...,i];Z[...,c]=z[...,i]
    q=Q.reshape(Q.shape[0],-1);z=Z.reshape(Z.shape[0],-1);gi=np.arange(q.shape[0])//128
  if nm.endswith('layers.0.mlp.down_proj'):print('zeros',np.unique(z)[:20],'q range',q.min(),q.max())
  return torch.from_numpy(((q-z[gi])*s[gi]).T.astype(np.float32).copy())
T=json.load(open(A+'textos.json'));ids=np.load(A+'ids_nuevos.npy').astype(np.int64);g=np.random.default_rng(seed)
sel=[]
for p,k in(('examen',nex),('noticias',nno)):
  for l in('en','es','zh'):
    c=[i for i,t in enumerate(T) if t['parte']==p and t['idioma']==l];sel+=sorted(g.choice(c,k,replace=False).tolist())
if len(sys.argv)>5:sel=list(range(int(sys.argv[5]),min(270,int(sys.argv[5])+12)))
cfg=Qwen2Config(**{k:v for k,v in json.load(open(path+'config.json')).items() if k not in('quantization_config','torch_dtype','architectures')});cfg._attn_implementation='sdpa'
x_ids=torch.from_numpy(ids[sel]);inp,tgt=x_ids[:,:-1],x_ids[:,1:]
E,dt=raw('model.embed_tokens.weight')
if which=='awq_of':
  a,b=H['lm_head.weight']['data_offsets'];f.seek(off+a);step=E.shape[1]*2*8192;eq=True
  for r in range(0,E.shape[0],8192):
    eq&=np.array_equal(np.frombuffer(f.read(min(step,(E.shape[0]-r)*E.shape[1]*2)),E.dtype),E[r:r+8192].ravel())
  print('lm_head==embed',eq)
emb=lambda ix:torch.from_numpy((E[ix].astype(np.uint32)<<16).view(np.float32) if dt=='BF16' else E[ix].astype(np.float32))
h=emb(inp.numpy());g_=emb(tgt.numpy()) if 0 else None;del E;pos=torch.arange(inp.shape[1])[None];pe=Qwen2RotaryEmbedding(cfg)(h[:1],pos);print('rope',cfg.rope_parameters if hasattr(cfg,'rope_parameters') else cfg.rope_theta);t0=time.time()
layer=Qwen2DecoderLayer(cfg,0).float().eval();names=[k for k,_ in layer.named_parameters()]
for i in range(cfg.num_hidden_layers):
  p=f'model.layers.{i}.';sd={k:(weight(p+k[:-7]) if k.endswith('proj.weight') else fl(p+k)) for k in names};layer.load_state_dict(sd,assign=True);del sd
  for j in range(0,len(h),4):
    o=layer(h[j:j+4],attention_mask=None,position_ids=pos,position_embeddings=pe);h[j:j+4]=o[0] if isinstance(o,tuple) else o
norm=Qwen2RMSNorm(cfg.hidden_size,cfg.rms_norm_eps);norm.load_state_dict({'weight':fl('model.norm.weight')});h=norm(h)
E,dt=raw('model.embed_tokens.weight');S=np.load(A+f'wiki/sellado/{which}.npy');out=[]
V=E.shape[0]
lse=torch.full(tgt.shape,-torch.inf);gold=(h*emb(tgt.numpy())).sum(-1)
for a in range(0,V,16384):
  W=emb(np.arange(a,min(a+16384,V)))
  for j in range(len(h)):lse[j]=torch.logaddexp(lse[j],torch.logsumexp(h[j]@W.T,-1))
loss=(lse-gold).double().mean(1).numpy()
for s,l in zip(sel,loss):print(s,T[s]['parte'],T[s]['idioma'],'mine %.6f sealed %.6f diff %+.2e'%(l,S[s],l-S[s]))
d=loss-S[sel];np.save(f'/private/tmp/claude-501/s/042050857586/scratchpad/verifica_nuevos/loss_{which}_{sel[0]}_{len(sel)}.npy',loss)
print(which,'n',len(sel),'max|diff| %.2e mean %+.2e'%(abs(d).max(),d.mean()),'t %.0fs maxrss %.0f MB'%(time.time()-t0,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20))
