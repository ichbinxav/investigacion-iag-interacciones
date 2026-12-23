"""Conjunta por gradiente proyectado sobre filas candidatas + cota certificada con el gradiente de TODAS las filas. Un presupuesto K por proceso."""
import sys,time,json,numpy as np,torch
torch.set_num_threads(2); D=torch.float64; Zf=np.load(sys.argv[1]); K=int(sys.argv[3]); Z={k:Zf[k] for k in('orig','q4','q8')}; X2=dict(np.load(sys.argv[4])) if len(sys.argv)>4 else {}
y=np.load(sys.argv[2])[:,1:].ravel(); W=np.arange(240)//24; T=lambda k,t: torch.from_numpy(Z[k][t]).to(D)
def proj(v,h,K):  # min sum h/2 (x-v)^2, 0<=x<=1, sum x=K
    lo=float((h*(v-1)).min())-1; hi=float((h*v).max())+1
    for _ in range(60):
        m=(lo+hi)/2; s=float((v-m/h).clamp(0,1).sum())
        if s>K: lo=m
        else: hi=m
    return (v-hi/h).clamp(0,1)
def resuelve(c,d,o,K,seg):
    lp=torch.log_softmax(o,1); p=lp.exp(); s=(p*(1-p)*((c-o)**2-(c+d-o)**2)).mean(0); M=min(len(s),max(4*K,12000)); I=torch.topk(s,M).indices; r=torch.ones(len(s),dtype=torch.bool); r[I]=False
    cr=torch.logsumexp(c[:,r],1); ci,di,pi=c[:,I],d[:,I],p[:,I]; ent=(p*lp).sum(1); base=ent-(p*c).sum(1)
    def fg(x,g=True):
        z=ci+di*x; L=torch.logaddexp(torch.logsumexp(z,1),cr); f=float((base+L-(pi*di)@x).mean()); return (f,((torch.exp(z-L[:,None])-pi)*di).mean(0)) if g else f
    x0=torch.zeros(M,dtype=D); x0[:K]=1; f0=fg(x0,False); q=torch.exp(ci-torch.logaddexp(torch.logsumexp(ci,1),cr)[:,None]); H=((torch.maximum(q,pi))*di**2).mean(0); H=H+1e-3*H.max()*0+1e-12+H.mean()*1e-3; step=1.
    x=x0.clone(); v=x.clone(); t=1.; fx=f0; t0=time.time(); best,bf=x0,f0; n=0
    while time.time()-t0<seg and n<600:
        fv,g=fg(v)
        while 1:
            u=proj(v-g/(H*step),H*step,K); fu=fg(u,False); dl=u-v
            if fu<=fv+float(g@dl)+step/2*float((H*dl*dl).sum())+1e-14: break
            step*=2
        t2=(1+(1+4*t*t)**.5)/2; v=u+(t-1)/t2*(u-x) if fu<=fx else u.clone(); t=t2 if fu<=fx else 1.; x,fx=u,fu; step=max(step*.9,1e-3); n+=1
        if n%10==0:
            b=torch.zeros_like(x); b[torch.topk(x,K).indices]=1; fb=fg(b,False)
            if fb<bf: best,bf=b,fb
    X=torch.zeros(len(s),dtype=D); X[I]=x; Xb=torch.zeros_like(X); Xb[I]=best; Xi=torch.zeros_like(X); Xi[I]=x0
    z=c+d*X; f=float((p*(lp-torch.log_softmax(z,1))).sum(1).mean()); G=((torch.softmax(z,1)-p)*d).mean(0); lb=f-float(G@X)+float(torch.topk(-G,K).values.sum())*-1
    return Xi,Xb,dict(individual=f0,conjunta=bf,relajada=f,cota=lb,fraccion=int(((x>1e-6)&(x<1-1e-6)).sum()),iter=n)
R={}; inf=[]
for i in range(5):
    e=np.isin(W,[2*i,2*i+1]); t=~e; c,o=T('q4',t),T('orig',t); d=T('q8',t)-c; Xi,Xb,j=resuelve(c,d,o,K,float(10)); inf.append(j)
    s=torch.softmax(o,1); s=(s*(1-s)*((c-o)**2-(c+d-o)**2)).mean(0); k20=max(1,round(K*64/152064)); r=torch.argsort(torch.argsort(-s.view(-1,64),1),1); Xw=(r<k20).view(-1).to(D)
    c,o=T('q4',e),T('orig',e); d=T('q8',e)-c; lp=torch.log_softmax(o,1); yy=torch.from_numpy(y[e].astype('i8'))[:,None]
    E={'original':o,'individual':c+d*Xi,'conjunta':c+d*Xb,'bloques64(%d filas)'%int(Xw.sum()):c+d*Xw}; E.update({k:torch.from_numpy(v[e]).to(D) for k,v in X2.items()})
    for k,z in E.items(): l=torch.log_softmax(z,1); R.setdefault(k,[]).append(torch.stack([(lp.exp()*(lp-l)).sum(1).view(2,24).mean(1),(-l.gather(1,yy)[:,0]).view(2,24).mean(1)]).numpy())
R={k:np.concatenate(v,1) for k,v in R.items()}; print('\nK=%d  %.1f MB'%(K,(152064*1848+K*1792+19008)/1e6),'calibracion',{k:round(float(np.mean([i[k] for i in inf])),5) for k in inf[0]})
for k,v in R.items(): print('  %-24s KL %.5f PPL %+.2f%%'%(k,v[0].mean(),100*(np.exp((v[1]-R['original'][1]).mean())-1)),'ventanas en que gana a la individual %d/10'%(v[0]<R['individual'][0]).sum())
np.savez(sys.argv[1].replace('logits.npz',f'res_{K}.npz'),**{k:v for k,v in R.items()})
