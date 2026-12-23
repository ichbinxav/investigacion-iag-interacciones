"""Examen WL28 sobre los archivos reales. uso: medir.py estados.npy tokens.npy idiomas.json salida.npz ZIP_WL27 dispositivo [max_docs]"""
import sys,os,json,time,zipfile,hashlib,numpy as np,torch
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from archivo import *
ef,tf,jf,of,zp,D=sys.argv[1:7]; c=os.path.dirname(os.path.abspath(__file__)); H=np.load(ef,mmap_mode='r'); tok=np.load(tf); J=json.load(open(jf)); lang=np.array([x['idioma'] for x in J] if isinstance(J,list) else J['idioma']); sel=np.arange(len(tok))
if len(sys.argv)>7: sel=np.concatenate([np.flatnonzero(lang==l)[-int(sys.argv[7]):] for l in dict.fromkeys(lang)])
pos=np.arange(0,512,2); ix=(sel[:,None]*512+pos).ravel() if len(H)==512*len(tok) else (sel[:,None]*256+np.arange(256)).ravel(); assert len(H) in(512*len(tok),256*len(tok)); h=torch.from_numpy(np.asarray(H[ix]).astype('f')); y=torch.from_numpy(tok[sel][:,1+pos].ravel().astype('i8')); n=len(h); t0=time.time(); say=lambda *a:print('[%4.0fs]'%(time.time()-t0),*a,flush=True)
raw=np.frombuffer(zipfile.ZipFile(zp).open('WL27_Qwen_GPTQ_Head.bin').read(),'u1'); assert hashlib.sha256(raw).hexdigest()=='7e620b037cd9841cc691591e6e6c3785eecefc73c6b6059e83782905944e5292'
bl=raw[16:].reshape(-1,154120); hi=np.unpackbits(bl[:,:8],axis=1,bitorder='little').astype(bool); sz=np.where(hi,3640,1848); o27=(24+np.arange(2376)[:,None]*154120+np.c_[np.zeros(2376,int),sz.cumsum(1)[:,:-1]]).ravel(); hi=hi.ravel()
def wl(a,b):
    w=np.empty((b-a,N),'f')
    for v,m in((True,3584),(False,1792)):
        r=np.flatnonzero(hi[a:b]==v); o=o27[a:b][r][:,None]; s=raw[o+np.arange(56)].copy().view('<f2').astype('f'); q=raw[o+56+np.arange(m)]
        if not v: q=np.stack([q&15,q>>4],2).reshape(len(r),N)
        w[r]=((q.reshape(len(r),28,128)-np.float32(127.5 if v else 7.5))*s[:,:,None]).reshape(len(r),N)
    return w
src=open(c+'/../wl27_prueba/evalua.py').read(); i=src.index('def q5k(x):'); exec(src[i:src.index('H=(',i)])   # mismo Q5_K que en la prueba congelada de WL27
S=np.load(c+'/seleccion.npz'); F=['wl28_15000','wl28_30000','wl28_45972']; L={k:Lector(f'{c}/{k}.bin') for k in F}
M={k:S[k] for k in F+['frec_30000','ingles_30000']}; M['int4']=np.zeros(V,bool); W=list(salida()); say('salida leida'); BS=2048
A=list(M)+['q5k','wl27']; Zo=torch.full((n,),-float('inf')); LZ={k:Zo.clone() for k in A}; DP={k:torch.zeros(n,dtype=torch.float64) for k in A}; TG={k:torch.zeros(n) for k in A+['orig']}; OK={k:torch.full((n,),-float('inf')) for k in A+['orig']}; PR={k:torch.zeros(n,dtype=torch.int64) for k in A+['orig']}
for a,w in W:
    x=torch.from_numpy(w.astype('f')).to(D)
    for b in range(0,n,8192): Zo[b:b+8192]=torch.logaddexp(Zo[b:b+8192],torch.logsumexp(h[b:b+8192].to(D)@x.T,1).cpu())
say('normalizador')
for a,w in W:
    x=torch.from_numpy(w.astype('f')).to(D); e=a+len(w); q={'4':restaura(*cuantiza(x,4)),'8':restaura(*cuantiza(x,8)),'q5k':q5k(x).reshape(-1,N),'wl27':torch.from_numpy(wl(a,e)).to(D)}; mk={k:torch.from_numpy(M[k][a:e]).to(D) for k in M}
    for k in F: assert torch.equal(torch.from_numpy(L[k].filas(a,e)).to(D),torch.where(mk[k][:,None],q['8'],q['4'])),('el archivo no coincide',k,a)
    for b in range(0,n,BS):
        g=h[b:b+BS].to(D); zo=g@x.T; p=torch.exp(zo-Zo[b:b+BS].to(D)[:,None]); z={k:g@v.T for k,v in q.items()}; z['orig']=zo; yy=y[b:b+BS]; s=torch.nonzero((yy>=a)&(yy<e)).ravel(); sd,yd=s.to(D),(yy[s]-a).to(D)
        for k in A+['orig']:
            u=torch.where(mk[k],z['8'],z['4']) if k in M else z[k]; v,j=u.max(1); v,j=v.cpu(),j.cpu()+a; m=v>OK[k][b:b+BS]; PR[k][b:b+BS]=torch.where(m,j,PR[k][b:b+BS]); OK[k][b:b+BS]=torch.maximum(OK[k][b:b+BS],v)
            if len(s): TG[k][b+s]=u[sd,yd].cpu()
            if k!='orig': LZ[k][b:b+BS]=torch.logaddexp(LZ[k][b:b+BS],torch.logsumexp(u,1).cpu()); DP[k][b:b+BS]+=(p*(zo-u)).sum(1).cpu().double()
say('medido; los tres archivos coinciden bit a bit con lo medido'); r=lambda t:t.reshape(len(sel),-1).numpy(); out=dict(idioma=lang[sel],y=r(y),nll_orig=r(Zo-TG['orig']),ok_orig=r(PR['orig']==y))
for k in A: out['kl_'+k]=r(DP[k]-Zo.double()+LZ[k].double()); out['nll_'+k]=r(LZ[k]-TG[k]); out['ok_'+k]=r(PR[k]==y)
assert all(np.isfinite(v).all() for k,v in out.items() if k!='idioma'); np.savez(of,**out); say('fin')
