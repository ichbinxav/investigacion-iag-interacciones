"""240 estados reales del 7B (cuerpo GPTQ) x salida original leida por rangos: puntuaciones exactas, a 4 bits y a 8 bits."""
import sys,json,struct,time,urllib.request,numpy as np,torch
from concurrent.futures import ThreadPoolExecutor
torch.set_num_threads(4)
B='https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4/resolve/e9c932ac1893a49ae0fc497ad6e1e86e2e39af20/'
def rng(f,a,b):
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(B+f,headers={'Range':f'bytes={a}-{b-1}'}),timeout=60) as r: d=r.read()
            assert len(d)==b-a; return d
        except Exception as e: err=e; time.sleep(2*k+1)
    raise err
for f in('model-00002-of-00002.safetensors','model-00001-of-00002.safetensors'):
    n=struct.unpack('<Q',rng(f,0,8))[0]; H=json.loads(rng(f,8,8+n))
    if 'lm_head.weight' in H: s0=8+n+H['lm_head.weight']['data_offsets'][0]; assert H['lm_head.weight']['dtype']=='F16' and H['lm_head.weight']['shape']==[152064,3584]; break

import zipfile,hashlib
zp=sys.argv[3]; D="cpu"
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
h=torch.from_numpy(np.load(sys.argv[1])).float(); Z={k:np.empty((len(h),152064),'f') for k in('wl27_archivo','q5k')}; C=4096; t0=time.time()
with ThreadPoolExecutor(6) as ex:
    P=list(range(0,152064,C)); fut=[]
    for i,a in enumerate(P):
        while len(fut)<min(6,len(P)-i): fut.append(ex.submit(lambda a:rng(f,s0+a*7168,s0+min(a+C,152064)*7168),P[i+len(fut)]))
        w=torch.from_numpy(np.frombuffer(fut.pop(0).result(),'<f2').astype('f')).view(-1,3584); b=a+len(w); Z['q5k'][:,a:b]=(h@q5k(w).view(-1,3584).T).numpy(); Z['wl27_archivo'][:,a:b]=(h@torch.from_numpy(wl(a,b)).T).numpy()
np.savez(sys.argv[2],**Z); print('fin',time.time()-t0)
