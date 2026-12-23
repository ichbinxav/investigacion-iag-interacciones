"""PHI-82/84: 40 criterios x 4000 tareas, evaluar un criterio en una tarea cuesta lo que cuesta la tarea (coste simulado).
Documento: 4.167.467 -> 3.217.644 (-22,8 %), 35 descartados, mismo ganador. Datos sinteticos MIOS: coste = tarea*multiplicador*ruido."""
import numpy as np, warnings
warnings.filterwarnings("ignore")
K,N=40,4000
def datos(g,s): 
    w=g.gamma(2,13,N); m=1+s*g.random(K); e=g.lognormal(0,.5,(K,N))/np.exp(.125); return w*m[:,None]*e, .3*w   # cota inferior valida no trivial (se recorta)
def poda(C,orden,L=None):
    """evalua criterio a criterio; corta cuando coste acumulado (+ cota de lo pendiente) supera al mejor completo"""
    fut=np.zeros(N+1) if L is None else np.r_[L[::-1].cumsum()[::-1],0]; mejor=np.inf; gas=0; desc=0; gan=None
    for i in orden:
        c=C[i].cumsum(); t=np.flatnonzero(c+fut[1:]>=mejor)
        if len(t): gas+=c[t[0]]; desc+=1
        else: gas+=c[-1]; mejor=c[-1]; gan=i
    return gas,gan,desc
def carrera(C,g,L=None):
    """rival exacto: avanza siempre el criterio con menor coste acumulado (+cota) -> A* sobre criterios; certifica el mismo ganador"""
    fut=np.zeros(N+1) if L is None else np.r_[L[::-1].cumsum()[::-1],0]
    ac=np.c_[np.zeros(K),C.cumsum(1)]; tot=ac[:,-1].min(); gas=0; desc=0
    for i in range(K):
        t=np.flatnonzero(ac[i]+fut>=tot-1e-9)[0] if ac[i,-1]>tot else N; gas+=ac[i,t]; desc+=t<N
    return gas,int(np.argmin(ac[:,-1])),desc
def halving(C,g,n0):
    """halving sucesivo con las mismas tareas para todos; el superviviente no se certifica"""
    v=np.arange(K); p=g.permutation(N); a=np.zeros(K); h=0; n=n0; gas=0
    while len(v)>1 and h<N:
        z=min(N,n); s=C[np.ix_(v,p[h:z])].sum(1); a[v]+=s; gas+=s.sum(); h=z; v=v[np.argsort(a[v])[:max(1,len(v)//2)]]; n*=2
    return gas,int(v[np.argmin(a[v])]),K-len(v)
for s in (.1,.3,1.):
    R={}
    for sem in range(60):
        g=np.random.default_rng(sem); C,L=datos(g,s); L=np.minimum(L,C.min(0)); T=C.sum(1); tot=T.sum(); b=T.argmin()
        fs={"poda (documento)":lambda:poda(C,g.permutation(K)),"poda + cota futura":lambda:poda(C,g.permutation(K),L),
            "carrera exacta":lambda:carrera(C,g),"carrera exacta + cota":lambda:carrera(C,g,L),"halving n0=50":lambda:halving(C,g,50),"halving n0=200":lambda:halving(C,g,200)}
        for k,f in fs.items(): x,j,d=f(); R.setdefault(k,[]).append((100*(1-x/tot),j==b,100*(T[j]/T[b]-1),d))
    print(f"diferencia maxima entre criterios {100*s:.0f} %")
    for k,v in R.items(): v=np.array(v,float); print(f"   {k:22s} ahorro {v[:,0].mean():5.1f} %  mismo ganador {100*v[:,1].mean():3.0f} %  sobrecoste del elegido {v[:,2].mean():.2f} % (max {v[:,2].max():.2f})  descartados {v[:,3].mean():.0f}")
