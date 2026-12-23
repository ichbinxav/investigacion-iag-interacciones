import os, itertools, numpy as np
from scipy.stats import beta
AQ=os.path.dirname(os.path.abspath(__file__)); U=AQ+'/../union_contexto/'
f=open(AQ+'/salida.txt','w')
def di(*a):
    s=' '.join(map(str,a)); print(s,flush=True); f.write(s+'\n'); f.flush()
rng=np.random.default_rng(3)
# A. contexto: recalcular desde las curvas
def carga(r,o):
    L=[np.load(U+f'curvas_{r}_{g}.npz') for g in range(4)]; c=lambda k:np.concatenate([l[k] for l in L])
    G,F,Q=c(o+'_G'),c(o+'_F'),c(o+'_Q').copy(); Q[G>=G[:,-1:]-1e-9]=-1; return G,F,Q
def cur(G,F,Q,us):
    i=np.arange(len(G)); r=[]
    for u in us: t=(Q<=u).argmax(1); r.append((G[i,t],F[i,t]))
    return np.array([x[0] for x in r]),np.array([x[1] for x in r])
us=np.geomspace(3e-4,.5,120); C=None; fr={}
for r in('R0','R2'):
    G,F,Q=carga(r,'aprendido'); g,h=cur(G,F,Q,us); C=G[:,-1].mean(); n=len(G)
    fr[r]={a:g[h.mean(1)<=a].mean(1).min() for a in(8/n,.0129)}; di(r,'n',n,'todo',round(C,1),{round(k,4):round(v,1) for k,v in fr[r].items()})
    if r=='R0':
        ex=[];co=[]
        for _ in range(200):
            p=rng.permutation(n);a,t=p[:n//2],p[n//2:]; fl=h[:,a].sum(1); ok=beta.ppf(.95,fl+1,len(a)-fl)<=.02; j=(len(ok) if ok.all() else int((~ok).argmax()))-1; ex.append(h[j][t].mean()); co.append(g[j][t].mean())
        di('R0 repetido con otros 200 repartos: coste',round(np.mean(co),1),'fallos',round(np.mean(ex),4),'reparto>2%',np.mean(np.array(ex)>.02))
rho=lambda G,H:(G-H)/(C-G)
di('rho 600/494',round(rho(599.8,493.9),3),'| a 0,5% estricto/historico',round(rho(fr['R0'][8/n],493.9),3),'| a ~1,3% estricto/todo a la vista',round(rho(599.8,439.5),3))
di('IC95 HotpotQA 18/574',beta.ppf(.025,18,557).round(4),beta.ppf(.975,19,556).round(4),'cota sup 95',beta.ppf(.95,19,556).round(4),'2Wiki 4/999 sup',beta.ppf(.95,5,995).round(4))
# B. teorema 5: minimo por fuerza bruta en tablas pequeñas (intervalos anidados)
mal=0
for _ in range(3000):
    m,Lv=4,3; s=rng.normal(size=m); w=s.argmax(); rad=np.sort(rng.random((m,Lv))*2,1)[:,::-1]; cen=s[:,None]+(rng.random((m,Lv))*2-1)*rad; Up=cen+rad; Lo=cen-rad
    Up=np.minimum.accumulate(Up,1); Lo=np.maximum.accumulate(Lo,1); Up=np.c_[Up,s]; Lo=np.c_[Lo,s]
    mn=[next(l for l in range(Lv+1) if Up[i,l]<=s[w]) if i!=w else None for i in range(m)]
    for v in itertools.product(range(Lv+1),repeat=m):
        if v[w]==Lv and all(Up[i,v[i]]<Lo[w,v[w]] for i in range(m) if i!=w): mal+=any(v[i]<mn[i] for i in range(m) if i!=w)
        # certificado con la ganadora sin leer entera: tampoco puede bajar de mn
        elif all(Up[i,v[i]]<Lo[w,v[w]] for i in range(m) if i!=w): mal+=any(v[i]<mn[i] for i in range(m) if i!=w)
di('T5 niveles por debajo del minimo:',mal,'en 3000 tablas')
# C. T6 con un factor >1
c=lambda *A:10*np.prod([a[0] for a in A])+10*np.prod([a[1] for a in A]); i=(.5,1.5); k=(1,.1); di('T6 con factor 1,5: solo i',20-c(i),'solo k',20-c(k),'juntos',20-c(i,k))
# D. T4 riesgo: muestras desiguales y cota agrupada ingenua (contraejemplo si n distinto)
from scipy.stats import binom
n1,n2,d=10,200,.05; peor=(0,)
for e1 in np.linspace(0,.6,61):
    for e2 in (0,.01,.05):
        N=n1+n2; P=np.convolve(binom.pmf(range(n1+1),n1,e1),binom.pmf(range(n2+1),n2,e2)); u=np.array([1 if t==N else beta.ppf(1-d,t+1,N-t) for t in range(N+1)]); peor=max(peor,(P[2*u<e1+e2-1e-12].sum(),round(e1,2),e2))
di('T4 con n desigual 10/200, sin corregir: peor prob. de fallo',peor,'permitida .05')
for r in('R0','R2'):
    g,h=cur(*carga(r,'aprendido'),np.r_[us,np.geomspace(3e-4,.5,2000)]); fl=h.sum(1); di(r,'aprendido, coste minimo con <=x fallos',{x:round(g[fl<=x].mean(1).min(),1) for x in(4,7,8,9,20,22)},'| solo rejilla de 120:',{x:round(g[:120][fl[:120]<=x].mean(1).min(),1) for x in(4,7,8,9,20,22)})
