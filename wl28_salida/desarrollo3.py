"""Desarrollo 3 de WL28, igual que el 2 pero con los formatos corregidos: rivales con la misma calibracion, mezcla de filas Q4_K/Q6_K y prueba dejando fuera un idioma. 15 textos por idioma para calibrar, otros 10 para medir."""
import sys,os,json,time,numpy as np,torch
c=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,c); from archivo import salida,V,N,cuantiza,restaura; from formatos import *
D=sys.argv[1]; prueba=len(sys.argv)>2; H=np.load(c+'/calib_estados.npy',mmap_mode='r'); lang=np.array(json.load(open(c+'/calib.json'))['idioma']); tok=np.load(c+'/calib.npy'); LG=['en','es','zh','ko','ar','hi']; t0=time.time(); say=lambda *a:print('[%4.0fs]'%(time.time()-t0),*a,flush=True)
nd=np.concatenate([np.arange((lang==l).sum()) for l in LG]); cal=nd<15; pos=np.arange(0,512,64 if prueba else 2)
def coge(m): d=np.flatnonzero(m); return torch.from_numpy(np.asarray(H[(d[:,None]*512+pos).ravel()]).astype('f')),torch.from_numpy(tok[d][:,1+pos].ravel().astype('i8')),np.repeat([LG.index(x) for x in lang[d]],len(pos))
Hc,yc,lc=coge(cal); He,ye,le=coge(~cal); W=list(salida()); W=W[:2] if prueba else W; VV=sum(len(w) for _,w in W); say('salida leida',VV)
im={'t':torch.stack([Hc[lc==l].pow(2).mean(0) for l in range(6)])}; im={**{'t':im['t'].mean(0).to(D)},**{j:im['t'][[l for l in range(6) if l!=j]].mean(0).to(D) for j in range(6)}}
def lz(h):
    o=torch.full((len(h),),-float('inf'))
    for a,w in W:
        x=torch.from_numpy(w.astype('f')).to(D)
        for b in range(0,len(h),8192): o[b:b+8192]=torch.logaddexp(o[b:b+8192],torch.logsumexp(h[b:b+8192].to(D)@x.T,1).cpu())
    return o
Zc,Ze=lz(Hc),lz(He); say('normalizadores'); sc={k:np.zeros((6,VV)) for k in('im','sin','propio')}
for a,w in W:
    x=torch.from_numpy(w.astype('f')).to(D); q={'im':(qk(x,4,im['t'])-x,q6(x,im['t'])-x),'sin':(qk(x,4)-x,q6(x)-x),'propio':(restaura(*cuantiza(x,4))-x,restaura(*cuantiza(x,8))-x)}
    for l in range(6):
        i=np.flatnonzero(lc==l)
        for b in range(0,len(i),4096):
            h=Hc[i[b:b+4096]].to(D); p=torch.exp(h@x.T-Zc[i[b:b+4096]].to(D)[:,None]); p=p*(1-p)
            for k,(e,f) in q.items(): sc[k][l,a:a+len(w)]+=(p*((h@e.T)**2-(h@f.T)**2)).sum(0).cpu().numpy()/len(i)
say('sensibilidad'); np.savez(c+'/sensibilidad3.npz',**sc) if not prueba else None
def top(s,K): m=np.zeros(VV,bool); m[np.argsort(-s,kind='stable')[:max(1,K*VV//V)]]=1; return m
KS={'311':5000,'320':14500,'330':25300,'337':33292,'366':64530}; sin=lambda s,j:np.delete(s,j,0).mean(0)
M={**{f'mix_im_{k}':('im',top(sc['im'].mean(0),K)) for k,K in KS.items()},'mix_sin_337':('sin',top(sc['sin'].mean(0),33292)),'propio_337':('propio',top(sc['propio'].mean(0),30000))}
Lo={**{f'mix_im_{k}':[top(sin(sc['im'],j),KS[k]) for j in range(6)] for k in('320','330','337','366')},'propio_337':[top(sin(sc['propio'],j),30000) for j in range(6)]}
F={'q4':lambda x:qk(x,4),'q5':lambda x:qk(x,5),'q6':q6,'q4im':lambda x:qk(x,4,im['t']),'q5im':lambda x:qk(x,5,im['t']),'q6im':lambda x:q6(x,im['t']),'p4':lambda x:restaura(*cuantiza(x,4)),'p8':lambda x:restaura(*cuantiza(x,8))}; PAR={'im':('q4im','q6im'),'sin':('q4','q6'),'propio':('p4','p8')}
A=['q4','q5','q6','q4im','q5im','q6im']+list(M)+['FUERA_'+k for k in('q4im','q5im',*Lo)]; n=len(He); LZ={k:torch.full((n,),-float('inf')) for k in A}; DP={k:torch.zeros(n,dtype=torch.float64) for k in A}; TG={k:torch.zeros(n) for k in A+['orig']}
def suma(k,ix,u,p,zo,s,yd):
    LZ[k][ix]=torch.logaddexp(LZ[k][ix],torch.logsumexp(u,1).cpu()); DP[k][ix]+=(p*(zo-u)).sum(1).cpu().double()
    if len(s): TG[k][ix[s]]=u[s.to(D),yd].cpu()
for a,w in W:
    x=torch.from_numpy(w.astype('f')).to(D); e=a+len(w); Q={k:f(x) for k,f in F.items()}
    for j in range(6):
        J={'q4im':qk(x,4,im[j]),'q5im':qk(x,5,im[j]),'q6im':q6(x,im[j]),'p4':Q['p4'],'p8':Q['p8']}; I=torch.from_numpy(np.flatnonzero(le==j))
        for b in range(0,len(I),2560):
            ix=I[b:b+2560]; h=He[ix].to(D); zo=h@x.T; p=torch.exp(zo-Ze[ix].to(D)[:,None]); yy=ye[ix]; s=torch.nonzero((yy>=a)&(yy<e)).ravel(); yd=(yy[s]-a).to(D)
            if len(s): TG['orig'][ix[s]]=zo[s.to(D),yd].cpu()
            z={k:h@v.T for k,v in Q.items()}; zj={k:h@v.T for k,v in J.items()}
            for k in('q4','q5','q6','q4im','q5im','q6im'): suma(k,ix,z[k],p,zo,s,yd)
            for k,(t,m) in M.items(): suma(k,ix,torch.where(torch.from_numpy(m[a:e]).to(D),z[PAR[t][1]],z[PAR[t][0]]),p,zo,s,yd)
            for k in('q4im','q5im'): suma('FUERA_'+k,ix,zj[k],p,zo,s,yd)
            for k,ms in Lo.items(): t='propio' if k[0]=='p' else 'im'; suma('FUERA_'+k,ix,torch.where(torch.from_numpy(ms[j][a:e]).to(D),zj[PAR[t][1]],zj[PAR[t][0]]),p,zo,s,yd)
    if a%32768==0: say('filas',e)
r=lambda t:t.reshape(-1,len(pos)).numpy(); out=dict(idioma=le.reshape(-1,len(pos))[:,0],nll_orig=r(Ze-TG['orig']))
for k in A: out['kl_'+k]=r(DP[k]-Ze.double()+LZ[k].double()); out['nll_'+k]=r(LZ[k]-TG[k])
np.savez(c+('/prueba3.npz' if prueba else '/desarrollo3.npz'),**out); say('fin')
