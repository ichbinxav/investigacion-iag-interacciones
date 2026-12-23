"""Evalua salidas alternativas sobre un unico cuerpo GPTQ leido por capas desde Hugging Face (sin guardarlo en disco).
uso: evalua.py tokens.npy(N,L+1) salida.npz ZIP_WL27 PKG [calib_estados.npy]"""
import sys,json,struct,time,urllib.request,zipfile,ctypes,hashlib,threading,queue,numpy as np,torch
from concurrent.futures import ThreadPoolExecutor
tokf,outf,zp,pk=sys.argv[1:5]; imp=sys.argv[5] if len(sys.argv)>5 else None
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
if imp is None: imp=outf.replace('.npz','_estados.npy'); np.save(imp,h.numpy())
pw=(np.load(imp)[:96]**2).mean(0); pw=np.ascontiguousarray(np.clip(pw/max(np.median(pw),1e-9),.02,200),'f')
so=ctypes.CDLL(pk+'/../scalar_export.so').round_weighted; so.argtypes=[ctypes.c_void_p]*2+[ctypes.c_int]*3+[ctypes.c_void_p]
raw=np.frombuffer(zipfile.ZipFile(zp).open('WL27_Qwen_GPTQ_Head.bin').read(),'u1'); assert hashlib.sha256(raw).hexdigest()=='7e620b037cd9841cc691591e6e6c3785eecefc73c6b6059e83782905944e5292'
bl=raw[16:].reshape(-1,154120); hi=np.unpackbits(bl[:,:8],axis=1,bitorder='little').astype(bool); sz=np.where(hi,3640,1848); off=(24+np.arange(2376)[:,None]*154120+np.c_[np.zeros(2376,int),sz.cumsum(1)[:,:-1]]).ravel(); hi=hi.ravel()
def wl(a,b):
    w=np.empty((b-a,3584),'f')
    for v,n in ((True,3584),(False,1792)):
        r=np.flatnonzero(hi[a:b]==v); o=off[a:b][r][:,None]; s=raw[o+np.arange(56)].copy().view('<f2').astype('f'); c=raw[o+56+np.arange(n)]
        if not v: c=np.stack([c&15,c>>4],2).reshape(len(r),3584)
        w[r]=((c.reshape(len(r),28,128)-np.float32(127.5 if v else 7.5))*s[:,:,None]).reshape(len(r),3584)
    return w
def q5k(x):
    X=x.reshape(-1,8,32); nm=31.; g=(X.pow(2).mean(-1,keepdim=True)).sqrt()+X.abs(); mn=X.amin(-1).clamp(max=0); R=(X.amax(-1)-mn).clamp(min=1e-20)
    La=((X-mn[...,None])*(nm/R)[...,None]).round().clamp(0,nm); bs_,bm=R/nm,mn.clone(); best=(g*(bs_[...,None]*La+mn[...,None]-X)**2).sum(-1); sw=g.sum(-1); sx=(g*X).sum(-1)
    for k in range(16):
        La=((X-mn[...,None])*((-0.5+0.1*k+nm)/R)[...,None]).round().clamp(0,nm); sl=(g*La).sum(-1); s2=(g*La*La).sum(-1); sq=(g*La*X).sum(-1); d=sw*s2-sl*sl; ok=d>0; d=torch.where(ok,d,1.)
        ts=(sw*sq-sx*sl)/d; tm=(s2*sx-sl*sq)/d; ng=tm>0; ts=torch.where(ng,sq/s2.clamp(min=1e-30),ts); tm=torch.where(ng,0.,tm); e=(g*(ts[...,None]*La+tm[...,None]-X)**2).sum(-1); up=ok&(e<best)
        bs_=torch.where(up,ts,bs_); bm=torch.where(up,tm,bm); best=torch.where(up,e,best)
    mi=-bm; ms,mm=bs_.amax(1,True),mi.amax(1,True); ls=(63*bs_/ms.clamp(min=1e-20)).round().clamp(0,63); lm=(63*mi/mm.clamp(min=1e-20)).round().clamp(0,63); ds,dm=(ms/63).half().float(),(mm/63).half().float()
    s,m=ds*ls,dm*lm; La=((X+m[...,None])/s.clamp(min=1e-20)[...,None]).round().clamp(0,nm); return (La*s[...,None]-m[...,None]).view(x.shape)
H=('fp16','wl27','int4','q5k'); n=len(h); lse={k:torch.full((n,),-float('inf')) for k in H}; top={k:v.clone() for k,v in lse.items()}; pred={k:torch.zeros(n,dtype=torch.int64) for k in H}; tgt={k:torch.zeros(n) for k in H}; eq=[0,0]; err={k:0. for k in H}; nn=0.
nxt=pool.submit
for a in range(0,152064,8192):
    b=min(a+8192,152064); w=big('lm_head.weight',a,b).astype('f'); lo=np.ascontiguousarray(w.copy()); so(lo.ctypes.data,pw.ctypes.data,lo.size//128,3584,4,None)
    z=wl(a,b); m=~hi[a:b]; eq[0]+=int((np.abs(lo[m]-z[m])<1e-7+1e-3*np.abs(z[m])).sum()); eq[1]+=int(m.sum())*3584; lo[m]=z[m]
    W0=torch.from_numpy(w).to(D); M={'fp16':W0,'wl27':torch.from_numpy(z).to(D),'int4':torch.from_numpy(lo).to(D),'q5k':q5k(W0)}; nn+=float((W0**2).sum())
    for k in H: err[k]+=float(((M[k]-W0)**2).sum())
    for c in range(0,n,4096):
        x=h[c:c+4096].to(D); yy=y[c:c+4096]
        for k in H:
            l=x@M[k].T; v,j=l.max(1); lse[k][c:c+4096]=torch.logaddexp(lse[k][c:c+4096],torch.logsumexp(l,1).cpu()); v=v.cpu(); g=v>top[k][c:c+4096]; pred[k][c:c+4096]=torch.where(g,j.cpu()+a,pred[k][c:c+4096]); top[k][c:c+4096]=torch.maximum(top[k][c:c+4096],v)
            s=torch.nonzero((yy>=a)&(yy<b)).ravel()
            if len(s): tgt[k][c+s]=l[s.to(D),(yy[s]-a).to(D)].cpu()
    say('salida filas',b)
R={}
for k in H: R['nll_'+k]=(lse[k]-tgt[k]).view(N,L).numpy(); R['ok_'+k]=(pred[k]==y).view(N,L).numpy()
np.savez(outf,**R); print(json.dumps(dict(filas4_iguales=eq[0]/eq[1],error_rel={k:(err[k]/nn)**.5 for k in H},ppl={k:float(np.exp(R['nll_'+k].mean())) for k in H})))
