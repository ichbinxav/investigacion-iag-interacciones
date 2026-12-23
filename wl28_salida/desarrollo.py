"""Desarrollo WL28: elige filas a 8 bits con 15 textos por idioma y mide en otros 10. Estados del 7B con cuerpo GPTQ. No usa el examen."""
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
def quant(w,bits,pasos=12):
    x=w.view(-1,128); nm=2**bits-1; lo=x.amin(1).clamp(max=0); hi=x.amax(1).clamp(min=0); best=torch.full((len(x),),1e30,device=x.device); out=torch.empty_like(x)
    for k in range(pasos if bits<8 else 1):
        c=1-0.03*k; s=((hi-lo)*c/nm).clamp(min=1e-12); z=(-lo*c/s).round(); q=(((x/s[:,None])+z[:,None]).round().clamp(0,nm)-z[:,None])*s[:,None]; e=((q-x)**2).sum(1); m=e<best; best[m]=e[m]; out[m]=q[m]
    return out.view_as(w)

import zipfile,hashlib
zp=sys.argv[3]; D="mps"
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
E='desarrollo'; H=np.load(sys.argv[1],mmap_mode='r'); J=json.load(open('wl28_salida/calib.json')); tok=np.load('wl28_salida/calib.npy'); lang=np.array(J['idioma']); LG=['en','es','zh','ko','ar','hi']; t0=time.time(); say=lambda *a: print('[%4.0fs]'%(time.time()-t0),*a,flush=True)
doc=np.arange(150); nd=np.concatenate([np.arange((lang==l).sum()) for l in LG]); cal=nd<15; pos=np.arange(0,512,2)
def coge(m): d=doc[m]; ix=(d[:,None]*512+pos).ravel(); return torch.from_numpy(np.asarray(H[ix]).astype('f')),torch.from_numpy(tok[d][:,1+pos].ravel().astype('i8')),np.repeat(np.array([LG.index(x) for x in lang[d]]),256),np.repeat(d,256)
Hc,yc,lc,_=coge(cal); He,ye,le,de=coge(~cal); C=4096; V=152064
with ThreadPoolExecutor(8) as ex: W=np.concatenate([np.frombuffer(b,'<f2').reshape(-1,3584) for b in ex.map(lambda a:rng(f,s0+a*7168,s0+min(a+C,V)*7168),range(0,V,C))])
say('salida',W.shape); B=8192
def lz(h):
    o=torch.full((len(h),),-float('inf'))
    for a in range(0,V,C):
        w=torch.from_numpy(W[a:a+C].astype('f')).to(D)
        for b in range(0,len(h),B): o[b:b+B]=torch.logaddexp(o[b:b+B],torch.logsumexp(h[b:b+B].to(D)@w.T,1).cpu())
    return o
Zc,Ze=lz(Hc),lz(He); say('normalizadores')
sc=np.zeros((6,V)); pm=np.zeros((6,V)); nl=np.bincount(lc,minlength=6)
for a in range(0,V,C):
    w=torch.from_numpy(W[a:a+C].astype('f')).to(D); d4,d8=quant(w,4)-w,quant(w,8)-w
    for l in range(6):
        ix=np.flatnonzero(lc==l)
        for b in range(0,len(ix),B):
            h=Hc[ix[b:b+B]].to(D); p=torch.exp(h@w.T-Zc[ix[b:b+B]].to(D)[:,None]); sc[l,a:a+C]+=(p*(1-p)*((h@d4.T)**2-(h@d8.T)**2)).sum(0).cpu().numpy(); pm[l,a:a+C]+=p.sum(0).cpu().numpy()
sc/=nl[:,None]; pm/=nl[:,None]; say('sensibilidad'); np.savez('wl28_salida/sensibilidad.npz',sens=sc,pmedia=pm)
fr=np.stack([np.bincount(tok[cal&(lang==l)].ravel(),minlength=V)/(cal&(lang==l)).sum() for l in LG])
def top(s,K): m=np.zeros(V,bool); m[np.argsort(-s,kind='stable')[:K]]=1; return m
KS=(5000,15000,30000,47520); M={'4 bits':np.zeros(V,bool),'8 bits':np.ones(V,bool)}
for K in KS: M.update({f'ingles_{K}':top(sc[0],K),f'multi_{K}':top(sc.mean(0),K),f'norm_{K}':top((sc/sc.sum(1,keepdims=True)).mean(0),K),f'frec_{K}':top(fr.mean(0)+1e-9*pm.mean(0),K),f'pmedia_{K}':top(pm.mean(0),K)})
r=np.argsort(np.argsort(-sc.mean(0).reshape(-1,64),1),1); M['bloques_47520']=(r<20).ravel()
N=list(M)+['q5k','wl27']; n=len(He); LZ={k:torch.full((n,),-float('inf')) for k in N}; DP={k:torch.zeros(n) for k in N}; TG={k:torch.zeros(n) for k in N+['orig']}
for a in range(0,V,C):
    w=torch.from_numpy(W[a:a+C].astype('f')).to(D); q={'4':quant(w,4),'8':quant(w,8),'q5k':q5k(w).view_as(w),'wl27':torch.from_numpy(wl(a,min(a+C,V))).to(D)}; mk={k:torch.from_numpy(M[k][a:a+C]).to(D) for k in M}
    for b in range(0,n,2048):
        h=He[b:b+2048].to(D); zo=h@w.T; p=torch.exp(zo-Ze[b:b+2048].to(D)[:,None]); z={k:h@v.T for k,v in q.items()}; y=ye[b:b+2048]; s=torch.nonzero((y>=a)&(y<a+C)).ravel(); yy=(y[s]-a).to(D); sd=s.to(D); TG['orig'][b+s]=zo[sd,yy].cpu()
        for k in N:
            u=torch.where(mk[k],z['8'],z['4']) if k in M else z[k]; LZ[k][b:b+2048]=torch.logaddexp(LZ[k][b:b+2048],torch.logsumexp(u,1).cpu()); DP[k][b:b+2048]+=(p*(zo-u)).sum(1).cpu()
            if len(s): TG[k][b+s]=u[sd,yy].cpu()
say('medido'); out={'nll_orig':(Ze-TG['orig']).view(-1,256).numpy(),'idioma':le.reshape(-1,256)[:,0]}
for k in N: out['kl_'+k]=(DP[k]-Ze+LZ[k]).view(-1,256).numpy(); out['nll_'+k]=(LZ[k]-TG[k]).view(-1,256).numpy()
np.savez('wl28_salida/desarrollo.npz',**out); say('fin')
