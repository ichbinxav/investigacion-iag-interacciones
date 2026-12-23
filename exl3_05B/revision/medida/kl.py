"""Revision 'medida': paso adelante propio de Qwen2.5 (CPU, float32), lector y descodificador EXL3 propios, KL propia. No importa brazo_x, ligero ni modelo.
uso: kl.py capas a b | kl.py kl | kl.py hf"""
import sys,json,struct,time,pathlib,numpy as np,torch,torch.nn.functional as F,urllib.request as U,warnings;warnings.filterwarnings('ignore')
from safetensors import safe_open
torch.set_num_threads(3);torch.set_grad_enabled(False);T0=time.time()
A=pathlib.Path(__file__).resolve().parents[2];AQ=pathlib.Path(__file__).resolve().parent;TMP=pathlib.Path('/private/tmp/claude-501/s/042050857586/scratchpad/rev_medida')
CAM='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/'
C=json.load(open(CAM+'config.json'));O=safe_open(CAM+'model.safetensors','pt');orig=lambda k:O.get_tensor(k).float()
URL='https://huggingface.co/blockblockblock/Qwen2.5-0.5B-Instruct-exl3-4.0bpw/resolve/7009334dc77ad71f6a98d942d6df3ec64017f565/model.safetensors'
def rango(a,z):
 for k in range(5):
  try:
   d=U.urlopen(U.Request(URL,headers={'Range':f'bytes={a}-{z-1}','User-Agent':'python'}),timeout=60).read();assert len(d)==z-a;return d
  except Exception as e:err=e;time.sleep(2+2*k)
 raise err
def cabecera():n=struct.unpack('<Q',rango(0,8))[0];h=json.loads(rango(8,8+n));return h,8+n
def tensor(buf,e,base):
 a,z=e['data_offsets'];b=buf[a-base:z-base];t={'I16':'<u2','F16':'<f2','BF16':'<u2','I32':'<i4'}[e['dtype']];v=np.frombuffer(b,t).reshape(e['shape'])
 return (v.astype('<u4')<<16).view('<f4') if e['dtype']=='BF16' else v
# --- descodificador propio: tabla de 65.536 palabras; ventana de 16 bits que acaba en el bit (t+1)K de un flujo de uint32, bit alto primero
x=(np.arange(65536,dtype='u8')*0xCBAC1FED&0xffffffff).astype('<u4');x=(x&np.uint32(0x8fff8fff))^np.uint32(0x3b603b60);h_=x.view('<f2').reshape(-1,2);TABLA=(h_[:,0].astype('f4')+h_[:,1].astype('f4')).astype('f2').astype('f4')
SITIO=np.array([((l%4)*2+(j&1)+8*((j>>1)&1))*16+(l//4)+8*(j>>2) for l in range(32) for j in range(8)]);assert len(set(SITIO))==256
def hada(n):
 return np.ones((1,1),"f4") if n==1 else np.block([[hada(n//2),hada(n//2)],[hada(n//2),-hada(n//2)]]).astype('f4')
H=hada(128)/np.float32(np.sqrt(128))
def dec(tr,suh,svh):
 a,b,k=tr.shape;K=k//16;w=np.ascontiguousarray(tr).reshape(-1,k).view('<u4').astype('u8');n=w.shape[1];s=(np.arange(256)*K+K-16)%(256*K);i=s//32
 v=((((w[:,i]<<np.uint64(32))|w[:,(i+1)%n])>>(48-s%32).astype('u8'))&np.uint64(65535)).astype('i4');q=np.empty(v.shape,'f4');q[:,SITIO]=TABLA[v]
 M=torch.from_numpy(q.reshape(a,b,16,16).transpose(0,2,1,3).reshape(a*16,b*16).copy());h=torch.from_numpy(H)
 M=torch.einsum('ij,gjn->gin',h,M.reshape(-1,128,b*16)).reshape(a*16,b*16);M=(M.reshape(a*16,-1,128)@h).reshape(a*16,b*16)
 return (M*torch.from_numpy(suh.astype('f4'))[:,None]*torch.from_numpy(svh.astype('f4'))[None]).T.contiguous()
# --- modelo propio
D,NH,NK=C['hidden_size'],C['num_attention_heads'],C['num_key_value_heads'];HD=D//NH;L=256
def norma(x,g):return x/torch.sqrt((x*x).mean(-1,keepdim=True)+C['rms_norm_eps'])*g
ang=torch.arange(L).double()[:,None]*C['rope_theta']**(-torch.arange(0,HD,2).double()/HD);co,se=ang.cos().float(),ang.sin().float();MASC=torch.full((L,L),float('-inf')).triu(1)
def gira(x):u,v=x[...,:HD//2],x[...,HD//2:];return torch.cat([u*co-v*se,v*co+u*se],-1)
def bloque(x,w):
 y=norma(x,w['input_layernorm.weight']);B=len(x);P=lambda m,z:z@w[m+'.weight'].T+(w[m+'.bias'] if m+'.bias' in w else 0)
 q,k,v=[P('self_attn.%s_proj'%c,y).view(B,L,n,HD).transpose(1,2) for c,n in(('q',NH),('k',NK),('v',NK))];q,k=gira(q),gira(k);r=NH//NK
 k,v=[z[:,:,None].expand(B,NK,r,L,HD).reshape(B,NH,L,HD) for z in(k,v)];a=torch.softmax(q@k.transpose(2,3)/HD**.5+MASC,-1)@v
 x=x+P('self_attn.o_proj',a.transpose(1,2).reshape(B,L,D));y=norma(x,w['post_attention_layernorm.weight']);return x+P('mlp.down_proj',F.silu(P('mlp.gate_proj',y))*P('mlp.up_proj',y))
MATS=['self_attn.q_proj','self_attn.k_proj','self_attn.v_proj','self_attn.o_proj','mlp.gate_proj','mlp.up_proj','mlp.down_proj']
TX=json.load(open(A/'textos.json'));ids=np.load(A/'ids_examen.npy').astype('i8')
IDX=[int(j) for l in('en','es','zh') for I in [[i for i,t in enumerate(TX) if t['parte']=='examen' and t['idioma']==l]] for j in np.array(I)[np.linspace(0,len(I)-1,12).round().astype(int)]]
def corre(x,w):return torch.cat([bloque(z,w) for z in x.split(6)])
def hf_capa(w,x):
 from transformers import Qwen2Config;from transformers.models.qwen2.modeling_qwen2 import Qwen2DecoderLayer,Qwen2RotaryEmbedding
 c=Qwen2Config(**C);c._attn_implementation='eager';c.rope_theta=C['rope_theta'];l=Qwen2DecoderLayer(c,0).float().eval();l.load_state_dict(w,strict=True);R=Qwen2RotaryEmbedding(config=c);p=torch.arange(L)[None]
 y=l(x,attention_mask=MASC[None,None],position_ids=p,position_embeddings=R(x,p));return y[0] if isinstance(y,tuple) else y
modo=sys.argv[1]
if modo=='capas':
 a,b=int(sys.argv[2]),int(sys.argv[3]);h,base=cabecera()
 if a==0:e=orig('model.embed_tokens.weight')[torch.from_numpy(ids[IDX][:,:-1])];s=dict(o=e,q=e.clone(),hf=e[::3].clone())
 else:s=torch.load(TMP/f'est{a}.pt')
 reg=[];sys.path.insert(0,str(A));import exl3 as X;ley=0
 for i in range(a,b):
  p=f'model.layers.{i}.';E={k[len(p):]:v for k,v in h.items() if k.startswith(p)};lo=min(v['data_offsets'][0] for v in E.values());hi=max(v['data_offsets'][1] for v in E.values());assert hi-lo<9e6,(hi-lo)
  t=time.time();buf=rango(base+lo,base+hi);ley+=len(buf);td=time.time()-t;G={k:tensor(buf,v,lo) for k,v in E.items()};wo={k[len(p):]:orig(k) for k in O.keys() if k.startswith(p)};we={};r=dict(capa=i)
  for k in wo:
   if k[:-7] in MATS and k.endswith('.weight'):
    m=k[:-7];Y=dec(G[m+'.trellis'],G[m+'.suh'],G[m+'.svh']);Z=torch.from_numpy(X.descodifica({'trellis':G[m+'.trellis'].view('<i2'),'suh':G[m+'.suh'],'svh':G[m+'.svh']}));we[k]=Y
    r[m]=[float(((Y-wo[k]).double()**2).sum()/(wo[k].double()**2).sum()),float((Y-Z).abs().max()/wo[k].abs().max())]
   else:v=torch.from_numpy(np.array(G[k],'f4'));we[k]=v;r['nc '+k]=[float((v-wo[k]).abs().max()),bool(torch.equal(v,wo[k]))]
  assert set(we)==set(wo);reg.append(r)
  s['o']=corre(s['o'],wo);s['q']=corre(s['q'],we);s['hf']=hf_capa(we,s['hf'])
  print(i,'bajada %.0f s'%td,'err rel',' '.join('%.5f'%r[m][0] for m in MATS),'| dif con ref max %.1e'%max(r[m][1] for m in MATS),'| normas y sesgos identicos',all(v[1] for k,v in r.items() if k.startswith('nc ')),'| propio-HF %.1e'%float((s['hf']-s['q'][::3]).abs().max()/s['q'].abs().max()),round(time.time()-T0),'s',flush=True)
 torch.save(s,TMP/f'est{b}.pt');json.dump(reg,open(AQ/f'capas_{a}_{b}.json','w'))
 if a:(TMP/f'est{a}.pt').unlink()
 print('leido MB',ley/1e6)
if modo=='kl':
 s=torch.load(TMP/'est24.pt');n=orig('model.norm.weight');E=orig('model.embed_tokens.weight');S=np.load(A/'resultados/sellado/exl3_4.npy');o=[]
 def lp(x):return torch.log_softmax((norma(x,n)@E.T).double(),-1)
 for j,i in enumerate(IDX):
  y=torch.from_numpy(ids[i,1:])[:,None];r=np.zeros(3)
  for c in range(0,L,64):
   P,Q=lp(s['o'][j,c:c+64]),lp(s['q'][j,c:c+64]);r+=[float((P.exp()*(P-Q)).sum()),-float(P.gather(1,y[c:c+64]).sum()),-float(Q.gather(1,y[c:c+64]).sum())]
  o.append([i,*(r/L)])
 o=np.array(o);np.save(AQ/'kl_propia.npy',o);d=o[:,1:]-S[:,IDX].T
 for i,r in enumerate(o):print(int(r[0]),TX[int(r[0])]['idioma'],'KL %.6f sellado %.6f dif %+.1e | orig %.5f dif %+.1e | brazo %.5f dif %+.1e'%(r[1],S[0,int(r[0])],d[i,0],r[2],d[i,1],r[3],d[i,2]))
 print('media KL propia',o[:,1].mean(),'sellada',S[0,IDX].mean(),'dif abs max',abs(d).max(0),'dif rel max KL',abs(d[:,0]/o[:,1]).max(),round(time.time()-T0),'s')
