"""Mismo problema que tres_ideas/sintetico.py (misma semilla), con: cuantos repartos distintos evalua 'la convexa', el redondeo solo,
y rivales que evaluan el error exacto: individual+intercambios, voraz, y azar con el MISMO numero de repartos evaluados."""
import sys,itertools,numpy as np
n,K,S,sem,it=(int(a) for a in sys.argv[1:6]); T=6; g=np.random.default_rng(sem); az=np.random.default_rng(999)
C=np.array(list(itertools.combinations(range(n),K))); X=np.zeros((len(C),n)); X[np.arange(len(C))[:,None],C]=1
sm=lambda z:np.exp(z-np.logaddexp.reduce(z,-1)[...,None]); R={}; ev={}
def pon(k,v,e): R.setdefault(k,[]).append(v); ev.setdefault(k,[]).append(e)
for s in range(S):
    o=g.normal(0,2,(T,n)); c=o+g.normal(0,.7,(T,n)); d=o-c; p=sm(o); H=(p*np.log(p)).sum(1).mean(); cuenta=[0]
    def f(x): cuenta[0]+=1; return H+(np.logaddexp.reduce(c+x*d,-1)-(p*(c+x*d)).sum(-1)).mean()
    q=np.exp(c-np.logaddexp.reduce(c,1)[:,None]); F=f(np.zeros(n))+(np.log1p((q*np.expm1(d))@X.T)-(p*d)@X.T).mean(0); op=F.min(); pon('optimo',op,len(X))
    def cambios(x):
        fx=f(x)
        while 1:
            b=min((f(x-np.eye(n)[i]+np.eye(n)[j]),i,j) for i in np.flatnonzero(x) for j in np.flatnonzero(x==0))
            if b[0]>=fx-1e-13: return fx
            x=x-np.eye(n)[b[1]]+np.eye(n)[b[2]]; fx=b[0]
    gi=(p*(1-p)*(c-o)**2).mean(0); xi=np.zeros(n); xi[np.argsort(-gi)[:K]]=1; pon('individual',f(xi),1)
    cuenta[0]=0; v=cambios(xi); pon('individual + intercambios',v,cuenta[0])
    x=np.zeros(n); cuenta[0]=0
    for _ in range(K): b=min((f(x+np.eye(n)[j]),j) for j in np.flatnonzero(x==0)); x=x+np.eye(n)[b[1]]
    pon('voraz',b[0],cuenta[0]); v=cambios(x); pon('voraz + intercambios',v,cuenta[0])
    x=xi.copy(); vis={}; 
    for k in range(it):
        gr=((sm(c+x*d)-p)*d).mean(0); v=np.zeros(n); v[np.argsort(gr)[:K]]=1; t=v.tobytes()
        if t not in vis: vis[t]=f(v)
        x=x+2/(k+2)*(v-x)
    rd=np.zeros(n); rd[np.argsort(-x)[:K]]=1; fr=f(rd); pon('convexa: solo redondeo',fr,1); m=len(set(vis)|{xi.tobytes(),rd.tobytes()})
    pon('convexa publicada (mejor de todo lo visto)',min([fr,f(xi)]+list(vis.values())),m); pon('azar, mismos repartos',F[az.choice(len(F),m,replace=False)].min(),m)
    cuenta[0]=0; v=cambios(rd); pon('convexa: redondeo + intercambios',v,1+cuenta[0])
op=np.array(R['optimo']); print(f'n={n} K={K} problemas={S} repartos posibles={len(X)} semilla={sem} pasos={it}')
for k,v in R.items(): e=np.array(v)-op; print(f'  {k:44s} optimo {int((e<1e-10).sum()):3d}/{S}  exceso medio {100*e.mean()/op.mean():6.2f} %  repartos evaluados (mediana) {np.median(ev[k]):.0f}')
