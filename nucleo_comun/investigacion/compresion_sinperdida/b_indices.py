# Longitudes ideales (entropia empirica + coste de tablas y de parametros) por matriz. Uso: b_indices.py gptq|awq
from st import *;import sys,time
nom=sys.argv[1];f=ST(GPTQ if nom=='gptq' else AWQ);O=ST(ORI);t0=time.time()
def nH(C):  # C [ctx,16] -> bits totales
    n=C.sum(1,keepdims=True);return -(C*np.log2(np.where(C>0,C/np.maximum(n,1),1))).sum()
def Hs(a): c=np.bincount(a.ravel()-a.min());c=c[c>0];return -(c*np.log2(c/c.sum())).sum()
out=open(f'b_{nom}.jsonl','w');tot={}
for l in range(24):
  for m in MODS:
    k=f'model.layers.{l}.{m}';q=q_gptq(f,k) if nom=='gptq' else q_awq(f,k);I,S=q.shape;G=I//128;N=q.size
    r=dict(l=l,m=m,N=N)
    r['H0']=nH(np.bincount(q.ravel(),minlength=16)[None])+16*12
    if nom=='gptq': z=np.full((G,S),8,np.uint8)
    else: z=z_awq(f,k);r['zeros']=Hs(z)
    x=q.astype(np.float32)-np.repeat(z,128,0).astype(np.float32);x2=(x*x)
    X=x2.reshape(G,128,S);a=X.mean(1)+1e-3
    u=np.round(2*np.log2(a)).astype(int)          # 2*log2(var)=4*log2(sigma): pasos de 1/4 de octava
    r['param_grupo']=Hs(u)
    if nom=='gptq': base=0;q2=q
    else: q2=(x+15).astype(np.uint8)
    A=32
    def ctx(c):
        c=c-c.min();nc=int(c.max())+1;return nH(np.bincount((c.astype(np.int64)*A+q2).ravel(),minlength=nc*A).reshape(nc,A)),nc
    h,nc=ctx(np.broadcast_to(np.repeat(u,128,0),q.shape));r['H_grupo']=h+nc*A*12
    b=np.ones(I,np.float32)
    for _ in range(3):
        ag=(X/b.reshape(G,128,1)).mean(1)+1e-3
        b=(x2/np.repeat(ag,128,0)).mean(1)+1e-3
    u=np.round(2*np.log2(ag)).astype(int);v=np.round(2*np.log2(b)).astype(int)
    r['param_prod']=Hs(u)+Hs(v);c=np.repeat(u,128,0)+v[:,None]
    lo,hi=np.percentile(c[::7,::5],[.2,99.8]).astype(int);c=np.clip(c,lo,max(hi,lo+1))
    h,nc=ctx(c);r['H_prod']=h+nc*A*12;r['nctx']=nc
    # escalas F16: patron de bits ~ logaritmo; residuo tras quitar efecto de salida y de bloque de entrada
    s=f.raw(k+'.scales').astype(np.int64);L=np.log2(f.raw(k+'.scales').view(np.float16).astype(np.float64))
    r['ns']=s.size;r['s_H0']=Hs(s)
    row=np.median(L,0);col=np.median(L-row,1);res=L-row-col[:,None];d=np.mean(abs(res))+1e-6
    mant=2.**np.floor(L);paso=1/(1024*np.log(2))*mant/2.**L   # ancho del escalon en log2
    r['s_lap']=float((np.log2(2*d)+abs(res)/d/np.log(2)-np.log2(paso)).sum()+ (S+G)*11)
    if nom=='gptq':
        w=bf(O.raw(k+'.weight')).T;sc=np.repeat(f.raw(k+'.scales').view(np.float16).astype(np.float32),128,0)
        e=(x*sc-w);r['err']=float((e*e).sum()/(w*w).sum())
        ss=sc*sc*2.**(c/2);cc=(c-c.min()).ravel()
        P=np.bincount(cc,(w*w/ss).ravel());D=np.bincount(cc,(e*e/ss).ravel());n=np.bincount(cc)
        ok=n>0;r['RD_gauss']=float((n[ok]*np.maximum(0,.5*np.log2(P[ok]/D[ok]))).sum())
    r={a:(float(b) if not isinstance(b,(str,int)) else b) for a,b in r.items()};out.write(json.dumps(r)+'\n');out.flush()
    for a,b in r.items():
        if a not in('l','m','err','nctx'): tot[a]=tot.get(a,0)+b
    if l==3: print(m,{a:(round(b/N,4) if a not in('l','m','N','err','nctx','ns') else b) for a,b in r.items()},flush=True)
N=tot['N'];print(nom,'capas',l+1,'pesos',N,{a:round(b/N,4) for a,b in tot.items()},'s/escala',tot['s_H0']/tot['ns'],tot['s_lap']/tot['ns'],round(time.time()-t0,1),'s')
json.dump(tot,open(f'b_{nom}_total.json','w'))
