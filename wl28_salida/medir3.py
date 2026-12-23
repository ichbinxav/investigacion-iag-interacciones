"""Examen WL28 v3. Lee los archivos reales. uso: medir3.py estados.npy tokens.npy textos.json salida.npz dispositivo archivo1.bin ..."""
import sys,os,json,time,numpy as np,torch
c=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,c); from archivo import salida,V,N; from formatos import *; from archivo2 import Lector
ef,tf,jf,of,D=sys.argv[1:6]; H=np.load(ef,mmap_mode='r'); tok=np.load(tf); J=json.load(open(jf)); lang=np.array([x['idioma'] for x in J]); pos=np.arange(0,512,2); assert len(H)==256*len(tok)
h=torch.from_numpy(np.array(H)); y=torch.from_numpy(tok[:,1+pos].ravel().astype('i8')); n=len(h); t0=time.time(); say=lambda *a:print('[%4.0fs]'%(time.time()-t0),*a,flush=True)
im=torch.from_numpy(np.load(c+'/seleccion3.npz')['im']).to(D); L={os.path.basename(f)[:-4]:Lector(f) for f in sys.argv[6:]}; F={'q5':lambda x:qk(x,5),'q6':q6,'q4im':lambda x:qk(x,4,im),'q5im':lambda x:qk(x,5,im),'q6im':lambda x:q6(x,im)}
W=list(salida()); say('salida leida'); A=list(F)+list(L); Zo=torch.full((n,),-float('inf')); LZ={k:Zo.clone() for k in A}; DP={k:torch.zeros(n,dtype=torch.float64) for k in A}; TG={k:torch.zeros(n) for k in A+['orig']}; MX={k:Zo.clone() for k in A+['orig']}; PR={k:torch.zeros(n,dtype=torch.int64) for k in A+['orig']}; BS=2048
for a,w in W:
    x=torch.from_numpy(w.astype('f')).to(D)
    for b in range(0,n,8192): Zo[b:b+8192]=torch.logaddexp(Zo[b:b+8192],torch.logsumexp(h[b:b+8192].to(D).float()@x.T,1).cpu())
say('normalizador')
for a,w in W:
    x=torch.from_numpy(w.astype('f')).to(D); e=a+len(w); Q={'orig':x,**{k:f(x) for k,f in F.items()},**{k:torch.from_numpy(l.filas(a,e)).to(D) for k,l in L.items()}}
    for b in range(0,n,BS):
        g=h[b:b+BS].to(D).float(); zo=g@x.T; p=torch.exp(zo-Zo[b:b+BS].to(D)[:,None]); yy=y[b:b+BS]; s=torch.nonzero((yy>=a)&(yy<e)).ravel(); sd,yd=s.to(D),(yy[s]-a).to(D)
        for k,q in Q.items():
            u=zo if k=='orig' else g@q.T; v,j=u.max(1); v,j=v.cpu(),j.cpu()+a; m=v>MX[k][b:b+BS]; PR[k][b:b+BS]=torch.where(m,j,PR[k][b:b+BS]); MX[k][b:b+BS]=torch.maximum(MX[k][b:b+BS],v)
            if len(s): TG[k][b+s]=u[sd,yd].cpu()
            if k!='orig': LZ[k][b:b+BS]=torch.logaddexp(LZ[k][b:b+BS],torch.logsumexp(u,1).cpu()); DP[k][b:b+BS]+=(p*(zo-u)).sum(1).cpu().double()
    if a%32768==0: say('filas',e)
r=lambda t:t.reshape(len(tok),-1).numpy(); out=dict(idioma=lang,grupo=np.array([x.get('grupo',i) for i,x in enumerate(J)]),y=r(y),nll_orig=r(Zo-TG['orig']),ok_orig=r(PR['orig']==y))
for k in A: out['kl_'+k]=r(DP[k]-Zo.double()+LZ[k].double()); out['nll_'+k]=r(LZ[k]-TG[k]); out['ok_'+k]=r(PR[k]==y); out['igual_'+k]=r(PR[k]==PR['orig'])
assert all(np.isfinite(v).all() for v in out.values() if v.dtype.kind=='f'); np.savez(of,**out); say('fin')
