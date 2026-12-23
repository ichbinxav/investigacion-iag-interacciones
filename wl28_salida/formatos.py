"""Q4_K, Q5_K y Q6_K: reimplementacion del algoritmo de llama.cpp (ggml-quants.c, leido el 2026-12-22), con o sin matriz de importancia por columna.
Version 3: con matriz incluye make_qp_quants (ajuste ponderado de las escalas y minimos de 6 bits), que faltaba en la version 2 y debilitaba sobre todo a Q5_K calibrado.
Bytes por fila de 3.584: Q4_K 2.016, Q5_K 2.464, Q6_K 2.940."""
import torch
BF={'q4':2016,'q5':2464,'q6':2940}
def qkx(x,w,nm,r0,dr,n):   # make_qkx2/3_quants; x,w: [B,32]
    mn=x.amin(1).clamp(max=0); mx=x.amax(1); z=mx<=mn; sw=w.sum(1); sx=(w*x).sum(1); R=torch.where(z,1.,mx-mn); sc=R/nm; L=((x-mn[:,None])*(nm/R)[:,None]).round().clamp(0,nm); best=(w*(sc[:,None]*L+mn[:,None]-x)**2).sum(1)
    for k in range(n+1):
        R=(mx-mn).clamp(min=1e-30); l=torch.nan_to_num((x-mn[:,None])*((r0+dr*k+nm)/R)[:,None],posinf=nm).clamp(0,nm).round()
        sl=(w*l).sum(1); s2=(w*l*l).sum(1); sq=(w*l*x).sum(1); D=sw*s2-sl*sl; ok=D>0; D=torch.where(ok,D,1.); ts=(sw*sq-sx*sl)/D; tm=(s2*sx-sl*sq)/D; p=tm>0
        ts=torch.where(p,sq/s2.clamp(min=1e-30),ts); tm=torch.where(p,0.,tm); e=(w*(ts[:,None]*l+tm[:,None]-x)**2).sum(1); up=ok&(e<best)&~z
        best=torch.where(up,e,best); sc=torch.where(up,ts,sc); mn=torch.where(up,tm,mn)
    return torch.where(z,0.,sc),-mn
def qp(x,w,nm):   # make_qp_quants; x,w: [B,8]
    mx=x.amax(1).clamp(min=0); z=mx<1e-15; m=torch.where(z,1.,mx); bi=nm/m; L=(bi[:,None]*x).round(); best=(w*(x-L/bi[:,None])**2).sum(1)
    for k in(-4,-3,-2,-1,1,2,3,4):
        t=(.1*k+nm)/m; l=(t[:,None]*x).round().clamp(max=nm); e=(w*(x-l/t[:,None])**2).sum(1); up=e<best; best=torch.where(up,e,best); bi=torch.where(up,t,bi)
    L=list((bi[:,None]*x).round().clamp(max=nm).unbind(1)); X=x.unbind(1); P=w.unbind(1); a0=sum(p*v*l for p,v,l in zip(P,X,L)); b0=sum(p*l*l for p,l in zip(P,L))
    for _ in range(5):
        for i in range(len(L)):
            a=a0-P[i]*X[i]*L[i]; b=b0-P[i]*L[i]**2; ok=(a>0)&(b>0); n=torch.where(ok,(X[i]*b/torch.where(ok,a,1.)).round().clamp(max=nm),L[i])
            a2=a+P[i]*X[i]*n; b2=b+P[i]*n*n; up=ok&(n!=L[i])&(a2*a2*b0>a0*a0*b2); L[i]=torch.where(up,n,L[i]); a0=torch.where(up,a2,a0); b0=torch.where(up,b2,b0)
    return torch.where(z,0.,torch.where(b0>0,a0/torch.where(b0>0,b0,1.),0.)),torch.where(z[:,None],0.,torch.stack(L,1))
def qk(x,bits,im=None,partes=False):
    X=x.reshape(-1,32); nm=2**bits-1
    if im is None: w=X.pow(2).mean(1,keepdim=True).sqrt()+X.abs(); s,m=qkx(X,w,nm,*((-1.,.1,20) if bits==4 else (-.5,.1,15)))
    else: w=im.expand(len(x),-1).reshape(-1,32)*((2*x.reshape(-1,256).pow(2).mean(1)).repeat_interleave(8)[:,None]+X*X).sqrt(); s,m=qkx(X,w,nm,-.9,.05,36)
    s,m=s.reshape(-1,8),m.reshape(-1,8)
    if im is None:
        f=lambda v:(lambda t:(t/63,(torch.where(t>0,63/torch.where(t>0,t,1.),0.)[:,None]*v).round().clamp(0,63)))(v.amax(1).clamp(min=0)); (d,ls),(dm,lm)=f(s),f(m)
    else: sw=w.sum(1).reshape(-1,8); d,ls=qp(s,sw,63); dm,lm=qp(m,sw,63)
    d,dm=d.half().float()[:,None],dm.half().float()[:,None]; S,M=(d*ls).reshape(-1,1),(dm*lm).reshape(-1,1); L=((X+M)/torch.where(S==0,1.,S)).round().clamp(0,nm); r=(S*L-M).reshape(x.shape); return (r,(ls,lm,d,dm,L)) if partes else r
def q6(x,im=None,partes=False):
    X=x.reshape(-1,16); w=X*X if im is None else im.expand(len(x),-1).reshape(-1,16); i=X.abs().argmax(1,keepdim=True); mx=X.gather(1,i)[:,0]; z=mx.abs()<1e-15; mx=torch.where(z,1.,mx); sc=torch.zeros_like(mx); best=torch.zeros_like(mx)
    for k in [0]+[k for k in range(-9,10) if k]:
        l=((-(32+.1*k)/mx)[:,None]*X).round().clamp(-32,31); a=(w*X*l).sum(1); b=(w*l*l).sum(1); ok=b>0; t=torch.where(ok,a/torch.where(ok,b,1.),0.); up=torch.ones_like(ok) if k==0 else ok&(a*a>best*b); sc=torch.where(up,t,sc); best=torch.where(up,t*a,best)
    sc=torch.where(z,0.,sc).reshape(-1,16); M=sc.gather(1,sc.abs().argmax(1,keepdim=True))[:,0]; z=M.abs()<1e-15; q=-128/torch.where(z,1.,M); d=torch.where(z,0.,1/q).half().float()[:,None]; l=torch.where(z[:,None],0.,(q[:,None]*sc).round().clamp(-128,127))
    S=(d*l).reshape(-1,1); L=(X/torch.where(S==0,1.,S)).round().clamp(-32,31); r=(S*L).reshape(x.shape); return (r,(l,d,L)) if partes else r
