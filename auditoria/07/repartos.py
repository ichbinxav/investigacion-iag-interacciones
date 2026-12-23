"""Repite con programa propio lo que RESULTADO_ENMIENDA1.md atribuye al revisor: repartos nuevos de calibrar/medir."""
import numpy as np, hashlib, math
D='selector_contexto/'
z=np.load(D+'rasgos.npz'); s=np.load(D+'puntuaciones_doc.npz'); ids=z['ids']; dom=z['dom']; N=len(ids)
Q=z['QD']; Y=z['YD'].astype(bool); C=z['TD'].astype(float); comp=np.bincount(Q,weights=C,minlength=N)
h=[int(hashlib.sha256(i.encode()).hexdigest(),16) for i in ids]; ent=np.array([x%2==0 and (x>>8)%3<2 for x in h]); conf0=np.array([x%2==0 and (x>>8)%3==2 for x in h]); med0=np.array([x%2==1 for x in h]); rest=np.flatnonzero(~ent); nc=conf0.sum()
print('entrenar',ent.sum(),'calibrar',nc,'medir',med0.sum())
ini=np.searchsorted(Q,np.arange(N+1)); assert (np.diff(Q)>=0).all()
def prep(p):
    ords=[]; ac=np.zeros((N,60)); mn=np.full(N,np.inf); pr=np.zeros(N,int); S=[]
    for q in range(N):
        a,b=ini[q],ini[q+1]; v=p[a:b]; o=np.argsort(-v,kind='stable'); c=np.r_[0,np.cumsum(C[a:b][o])]; ac[q,:len(c)]=c; ac[q,len(c):]=c[-1]; r=np.empty(b-a,int); r[o]=np.arange(1,b-a+1); y=Y[a:b]
        if y.any(): mn[q]=v[y].min(); pr[q]=r[y].max()
        S.append(np.sort(-v))
    return ac,mn,pr,S
P={n:prep(s[n]) for n in ('PUENTE','FUERTE')}
def regla(n,cal,med,a):
    ac,mn,pr,S=P[n]; m=len(cal); k=int(math.floor(a*(m+1))); tau=np.sort(mn[cal])[k-1]; K=np.sort(pr[cal])[int(math.ceil((1-a)*(m+1)))-1]
    nu=np.array([np.searchsorted(S[q],-tau,side='right') for q in med]); u=ac[med,nu]; f=ac[med,K]
    return u.sum()/comp[med].sum(),f.sum()/comp[med].sum(),(mn[med]<tau).mean(),(pr[med]>K).mean(),K,u,f
r=regla('PUENTE',np.flatnonzero(conf0),np.flatnonzero(med0),.02); print('reparto publicado PUENTE 2%%: UMBRAL %.3f FIJO %.3f fallos %.4f %.4f K=%d ahorro %+.1f%%'%(*r[:5],100*(r[0]/r[1]-1)))
g=np.random.default_rng(4242)
for a in (.02,.05):
    A=[]
    for t in range(600):
        p=g.permutation(rest); cal,med=p[:nc],p[nc:]; x=regla('PUENTE',cal,med,a); y=regla('FUERTE',cal,med,a); hot=dom[med]; A.append([100*(x[0]/x[1]-1),100*x[0],100*x[2],100*(x[0]/y[0]-1),x[4]])
    A=np.array(A); q=lambda j:np.percentile(A[:,j],[2.5,50,97.5]).round(1)
    print('alfa',a,'ahorro',q(0),'| contexto',q(1),'| fallos',q(2),'media %.2f'%A[:,2].mean(),'| PUENTE/FUERTE',q(3),'| >=15%% en %.0f%% de repartos'%(100*(A[:,0]<=-15).mean()),'| K',np.unique(A[:,4],return_counts=True))
# calibrar por banco: arregla el fallo desigual?
for a in (.02,.05):
    B={}
    for t in range(200):
        p=g.permutation(rest); cal,med=p[:nc],p[nc:]; tot=0; full=0; ac,mn,pr,S=P['PUENTE']
        for d in np.unique(dom):
            c1,m1=cal[dom[cal]==d],med[dom[med]==d]; x=regla('PUENTE',c1,m1,a); k=int(math.floor(a*(nc+1))); tau=np.sort(mn[cal])[k-1]; B.setdefault((d,'comun'),[]).append(100*(mn[m1]<tau).mean()); B.setdefault((d,'por banco'),[]).append(100*x[2]); tot+=x[5].sum(); full+=comp[m1].sum()
        B.setdefault('contexto por banco',[]).append(100*tot/full); B.setdefault('contexto comun',[]).append(100*regla('PUENTE',cal,med,a)[0])
    print('alfa',a,{str(k):(round(np.mean(v),2)) for k,v in B.items()})
