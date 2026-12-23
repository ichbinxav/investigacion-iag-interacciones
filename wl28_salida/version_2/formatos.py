"""Q4_K, Q5_K y Q6_K (reimplementacion del algoritmo de llama.cpp) con o sin matriz de importancia por columna.
Bytes por fila de 3.584: Q4_K 2.016, Q5_K 2.464, Q6_K 2.940."""
import torch
BF={'q4':2016,'q5':2464,'q6':2940}
def qk(x,bits,im=None,partes=False):
    X=x.reshape(-1,8,32); nm=2.**bits-1; ms2=x.reshape(-1,256).pow(2).mean(1)[:,None,None]
    if im is None: g=X.pow(2).mean(-1,keepdim=True).sqrt()+X.abs(); paso=[-.5+.1*k for k in range(16)]
    else: g=im.expand(len(x),-1).reshape(-1,8,32)*(2*ms2+X*X).sqrt(); paso=[-.9+.05*k for k in range(37)]
    if bits==4 and im is None: paso=[-1+.1*k for k in range(21)]
    mn=X.amin(-1).clamp(max=0); R=(X.amax(-1)-mn).clamp(min=1e-20); La=((X-mn[...,None])*(nm/R)[...,None]).round().clamp(0,nm); bs,bm=R/nm,mn.clone(); best=(g*(bs[...,None]*La+mn[...,None]-X)**2).sum(-1); sw=g.sum(-1); sx=(g*X).sum(-1)
    for k in paso:
        La=((X-mn[...,None])*((k+nm)/R)[...,None]).round().clamp(0,nm); sl=(g*La).sum(-1); s2=(g*La*La).sum(-1); sq=(g*La*X).sum(-1); d=sw*s2-sl*sl; ok=d>0; d=torch.where(ok,d,1.)
        ts=(sw*sq-sx*sl)/d; tm=(s2*sx-sl*sq)/d; ng=tm>0; ts=torch.where(ng,sq/s2.clamp(min=1e-30),ts); tm=torch.where(ng,0.,tm); e=(g*(ts[...,None]*La+tm[...,None]-X)**2).sum(-1); up=ok&(e<best)
        bs=torch.where(up,ts,bs); bm=torch.where(up,tm,bm); best=torch.where(up,e,best)
    mi=-bm; ms,mm=bs.amax(1,True),mi.amax(1,True); ls=(63*bs/ms.clamp(min=1e-20)).round().clamp(0,63); lm=(63*mi/mm.clamp(min=1e-20)).round().clamp(0,63); ds,dm=(ms/63).half().float(),(mm/63).half().float()
    s,m=ds*ls,dm*lm; La=((X+m[...,None])/s.clamp(min=1e-20)[...,None]).round().clamp(0,nm); w=(La*s[...,None]-m[...,None]).reshape(x.shape); return (w,(ls,lm,ds,dm,La)) if partes else w
def q6(x,im=None,partes=False):
    X=x.reshape(-1,16,16); g=X*X if im is None else im.expand(len(x),-1).reshape(-1,16,16)*(x.reshape(-1,256).pow(2).mean(1)[:,None,None]+X*X).sqrt()
    mx=X.gather(-1,X.abs().argmax(-1,keepdim=True)); mx=torch.where(mx.abs()<1e-20,1e-20,mx); bv=torch.full(X.shape[:2],-1.,device=x.device); bs=torch.zeros_like(bv)
    for k in range(-9,10):
        L=(X*(-(32+.1*k)/mx)).round().clamp(-32,31); a=(g*X*L).sum(-1); b=(g*L*L).sum(-1).clamp(min=1e-30); v=a*a/b; up=v>bv; bv=torch.where(up,v,bv); bs=torch.where(up,a/b,bs)
    M=bs.gather(1,bs.abs().argmax(1,keepdim=True)); M=torch.where(M.abs()<1e-20,1e-20,M); d=(M/-128).half().float(); l=torch.where(d==0,0.,bs/torch.where(d==0,1.,d)).round().clamp(-128,127); s=(d*l)[...,None]; t=torch.where(s.abs()<1e-20,1e-20,s); L=(X/t).round().clamp(-32,31); w=(L*s).reshape(x.shape); return (w,(l,d,L)) if partes else w
