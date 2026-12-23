"""Evalua salidas alternativas sobre un unico cuerpo GPTQ leido por capas desde Hugging Face (sin guardarlo en disco).
uso: evalua.py tokens.npy(N,L+1) salida.npz ZIP_WL27 PKG [calib_estados.npy]"""
import sys,json,struct,time,urllib.request,zipfile,ctypes,hashlib,threading,queue,numpy as np,torch
from concurrent.futures import ThreadPoolExecutor
tokf,outf=sys.argv[1:3]
B='https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4/resolve/e9c932ac1893a49ae0fc497ad6e1e86e2e39af20/'
D='mps'; t0=time.time(); say=lambda *a: print(f'[{time.time()-t0:6.0f}s]',*a,flush=True)
def rng(f,a,b,n=0):
    for k in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(B+f,headers={'Range':f'bytes={a}-{b-1}'}),timeout=60) as r: d=r.read()
            assert len(d)==b-a; return d
        except Exception as e: time.sleep(2*(k+1)); err=e
    raise err
E={}
for f in ('model-00001-of-00002.safetensors','model-00002-of-00002.safetensors'):
    n=struct.unpack('<Q',rng(f,0,8))[0]
    for k,v in json.loads(rng(f,8,8+n)).items():
        if k!='__metadata__': E[k]=(f,8+n+v['data_offsets'][0],8+n+v['data_offsets'][1],v['dtype'],v['shape'])
NT={'F16':'<f2','I32':'<i4'}; pool=ThreadPoolExecutor(8)
def big(k,a=None,b=None):
    f,s,e,t,sh=E[k]
    if a is not None: w=(e-s)//sh[0]; s,e=s+a*w,s+b*w; sh=[b-a]+sh[1:]
    p=list(range(s,e,8<<20))+[e]; d=b''.join(pool.map(lambda i:rng(f,p[i],p[i+1]),range(len(p)-1)))
    return np.frombuffer(d,NT[t]).reshape(sh)
def layer(i): p=f'model.layers.{i}.'; return {k[len(p):]:big(k) for k in E if k.startswith(p)}
tok=np.load(tokf).astype('i8'); N,L=tok.shape[0],tok.shape[1]-1; y=torch.from_numpy(tok[:,1:].ravel()); inp=tok[:,:-1]
u,inv=np.unique(inp,return_inverse=True); emb=np.empty((len(u),3584),'f')
for a in range(0,152064,16384):
    b=min(a+16384,152064); m=(u>=a)&(u<b)
    if m.any(): emb[m]=big('model.embed_tokens.weight',a,b)[u[m]-a]
h=torch.from_numpy(emb[inv.reshape(N,L)]); del emb; say('entrada',h.shape)
q=queue.Queue(2); threading.Thread(target=lambda:[q.put(layer(i)) for i in range(28)],daemon=True).start()
sh8=torch.arange(0,32,4,dtype=torch.int32,device=D)
def dec(T,r):
    w=torch.from_numpy(T[r+'.qweight'].copy()).to(D); s=torch.from_numpy(T[r+'.scales'].astype('f')).to(D); z=torch.from_numpy(T[r+'.qzeros'].copy()).to(D); g=torch.from_numpy(T[r+'.g_idx'].astype('i8')).to(D)
    z=((z[...,None]>>sh8)&15).reshape(len(s),-1).float()+1; o=[]
    for a in range(0,w.shape[1],4096):
        x=((w[:,None,a:a+4096]>>sh8[None,:,None])&15).reshape(w.shape[0]*8,-1).float(); o.append(((x-z[:,a:a+4096][g])*s[:,a:a+4096][g]).T)
    b=torch.from_numpy(T[r+'.bias'].astype('f')).to(D) if r+'.bias' in T else None
    return torch.cat(o),b
nrm=lambda x,w: x*torch.rsqrt(x.pow(2).mean(-1,keepdim=True)+1e-6)*w
ang=torch.arange(L,device=D,dtype=torch.float32)[:,None]*torch.tensor(1e6**(-np.arange(64)/64),dtype=torch.float32,device=D); co,si=torch.cat([ang,ang],1).cos(),torch.cat([ang,ang],1).sin()
rot=lambda t: t*co+torch.cat([-t[...,64:],t[...,:64]],-1)*si
F=torch.nn.functional; bs=max(1,4096//L)
for i in range(28):
    T=q.get(); P={r:dec(T,r) for r in ('self_attn.q_proj','self_attn.k_proj','self_attn.v_proj','self_attn.o_proj','mlp.gate_proj','mlp.up_proj','mlp.down_proj')}
    n1,n2=(torch.from_numpy(T[k+'.weight'].astype('f')).to(D) for k in ('input_layernorm','post_attention_layernorm')); del T
    lin=lambda r,x: F.linear(x,*P[r])
    for a in range(0,N,bs):
        x=h[a:a+bs].to(D); z=nrm(x,n1); S=lambda t:t.view(len(x),L,-1,128).transpose(1,2)
        Q,K,V=S(lin('self_attn.q_proj',z)),S(lin('self_attn.k_proj',z)),S(lin('self_attn.v_proj',z))
        o=F.scaled_dot_product_attention(rot(Q),rot(K).repeat_interleave(7,1),V.repeat_interleave(7,1),is_causal=True).transpose(1,2).reshape(len(x),L,3584)
        x=x+lin('self_attn.o_proj',o); z=nrm(x,n2); x=x+lin('mlp.down_proj',F.silu(lin('mlp.gate_proj',z))*lin('mlp.up_proj',z)); h[a:a+bs]=x.cpu()
    del P; torch.mps.empty_cache(); say('capa',i,'norma',round(float(h.norm(dim=-1).mean()),2))
    assert torch.isfinite(h).all()
nf=torch.from_numpy(big('model.norm.weight').astype('f')); h=nrm(h,nf).view(-1,3584)
h=h.view(N,L,-1)[:,::int(sys.argv[3]) if len(sys.argv)>3 else 1].reshape(-1,3584); np.save(outf,h.numpy().astype('f2')); say('guardado',h.shape,'max',float(h.abs().max()))
