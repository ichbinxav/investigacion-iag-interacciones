"""Refutacion 4 (dinamica). Codigo propio, vectorizado. uso: r4_dinamica.py omp | desacuerdo SEMILLA"""
import numpy as np, sys, itertools, time
from scipy.stats import binom
np.seterr(all="ignore")
if sys.argv[1]=="omp":
    # PHI-150: x'=a x+c x_prev+b g(x)+u ; g seno o x^3 (mitad y mitad). ¿Cuanto acierta cada seleccion segun la biblioteca?
    def datos(g,U,s,n=300):
        while True:
            a,c,b=g.uniform(.2,.6)*g.choice([-1,1]),g.uniform(.1,.3),g.uniform(.15,.4)*g.choice([-1,1]); k=g.integers(2); u=U*g.uniform(-1,1,n); x=np.zeros(n+2)
            for t in range(n):
                p=x[t+1]; x[t+2]=a*p+c*x[t]+b*(np.sin(p) if k==0 else p-p**3/6)+u[t]+s*g.normal()
            if np.abs(x).max()<20: return k,x,u
    def ajuste(X,y,S):
        Q,R=np.linalg.qr(X[:,S]); r=y-Q@(Q.T@y); return r-Q@(Q.T@r)
    def bic(X,y,S):
        n=len(y); r=ajuste(X,y,S) if S else y; return n*np.log(max(r@r/n,1e-30))+len(S)*np.log(n)
    def exh(X,y): return min((bic(X,y,list(S)),S) for k in range(1,X.shape[1]+1) for S in itertools.combinations(range(X.shape[1]),k))[1]
    def omp(X,y,poda):
        N=X/np.linalg.norm(X,axis=0); S=[]; r=y; me=(bic(X,y,[]),())
        for _ in range(X.shape[1] if poda else min(6,X.shape[1])):
            c=np.abs(N.T@r); c[S]=-1; S=S+[int(np.argmax(c))]; r=ajuste(N,y,S); b=bic(N,y,S)
            if b<me[0]: me=(b,tuple(S))
        while poda and len(S)>1:
            b,S=min((bic(N,y,[z for z in S if z!=q]),[z for z in S if z!=q]) for q in S)
            if b<me[0]: me=(b,tuple(S))
        return tuple(sorted(me[1]))
    print("aciertos exactos de 150 (%). Documento: 19/30 = 63 %. Ruido 1e-5, 300 pasos")
    for U in (.2,.5,1.,2.):
        c={}
        for s in range(150):
            g=np.random.default_rng([4,s]); k,x,u=datos(g,U,1e-5); p,q,y=x[1:-1],x[:-2],x[2:]
            G=np.stack([p,q,np.sin(p),p**3,p*p,u,np.ones_like(p)],1); ch=G[:,:4]
            vg=(0,1,2,5) if k==0 else (0,1,3,5); vc=vg[:3]
            for nom,X,yy,v in (("7 terminos, u dentro",G,y,vg),("4 terminos, u restada",ch,y-u,vc)):
                for m,f in (("BIC exhaustivo",exh),("OMP",lambda X,y: omp(X,y,0)),("OMP con marcha atras",lambda X,y: omp(X,y,1))):
                    if m=="BIC exhaustivo" and s>=60 and len(v)==4: continue
                    c.setdefault((nom,m),[]).append(tuple(sorted(f(X,yy)))==v)
        print(f" entrada ±{U:g}: "+" | ".join(f"{a}, {b}: {100*np.mean(v):.0f}" for (a,b),v in c.items()),flush=True)
    print("si OMP acertara el 38 % (su maximo), probabilidad de 19 o mas de 30:",binom.sf(18,30,.38))
if sys.argv[1]=="desacuerdo":
    # PHI-154: tres leyes con el mismo arranque; mismos rangos de coeficientes que el revisor, ruido 5 % del rango de entrada. ¿Se mantiene la ventaja? ¿y si la verdad NO esta entre las tres?
    M=1500; T=80; U=1.; s=.05*U; base=int(sys.argv[2])
    F=[np.sin,lambda x:x-x**3/6,lambda x:x/(1+x*x/6)]; FUERA=lambda x: np.tanh(x)
    def corre(pol,fuera=False):
        g=np.random.default_rng([154,base]); v=np.arange(M)%3; a=g.uniform(.1,.4,M); c=g.uniform(.1,.3,M); b=g.uniform(.3,.8,M); E=g.normal(size=(T,M))*s; V=g.uniform(-1,1,(T,M,2))
        x=np.zeros(M); p=np.zeros(M); G=np.zeros((M,3,4,4)); H=np.zeros((M,3,4)); yy=np.zeros(M); u=np.zeros(M); I=np.arange(M); rej=np.linspace(-U,U,21); sal={}
        for t in range(T):
            if pol=="uniforme": u=U*V[t,:,0]
            elif pol=="extremos": u=U*np.sign(V[t,:,0])
            elif pol=="sostenidas": u=np.where((V[t,:,1]<-.6)|(t==0),U*np.sign(V[t,:,0])*(1-.4*np.abs(g.uniform(-1,1,M))),u)
            elif pol=="escalera": u=np.full(M,U*np.array([1,1,1,-1,-1,-1,.6,.6,.6,-.6,-.6,-.6])[t%12])       # rival tonto: escalera fija escrita a mano
            else:
                if t<6: u=U*V[t,:,0]
                else:
                    W=np.linalg.solve(G+1e-9*np.eye(4),H[...,None])[...,0]; r=yy[:,None]-(W*H).sum(2); o=np.argsort(r,1); i,j=o[:,0],o[:,1]
                    def ley(m,w,x_,p_): return w[:,0]*x_+w[:,1]*p_+w[:,2]*np.choose(m,[f(x_) for f in F])
                    wi,wj=W[I,i],W[I,j]; b0=ley(i,wi,x,p); me=np.full(M,-1.); u=np.zeros(M)
                    for q in rej:
                        z=b0+wi[:,3]*q; d=np.abs(ley(i,wi,z,x)-ley(j,wj,z,x)); k=d>me; me[k]=d[k]; u[k]=q
            nl=FUERA(1.6*x) if fuera else np.choose(v,[f(x) for f in F]); y=a*x+c*p+b*nl+u+E[t]
            for m,f in enumerate(F):
                X=np.stack([x,p,f(x),u],1); G[:,m]+=X[:,:,None]*X[:,None]; H[:,m]+=X*y[:,None]
            yy+=y*y; p,x=x,y
            if t+1 in (20,40,80):
                W=np.linalg.solve(G+1e-9*np.eye(4),H[...,None])[...,0]; r=np.maximum(yy[:,None]-(W*H).sum(2),1e-12); k=r.argmin(1); pe=1/np.sum((r/r[I,k][:,None])**(-(t+1)/2),1); sal[t+1]=((k==v),pe>.95)
        return sal
    R={p:corre(p) for p in ("uniforme","extremos","sostenidas","escalera","desacuerdo")}
    for p,r in R.items(): print(f"  {p:11s} acierto con 20/40/80: "+" / ".join(f"{100*r[n][0].mean():.1f}" for n in r)+f" | declara {100*r[80][1].mean():.0f} %, error al declarar {100*(~r[80][0][r[80][1]]).mean():.1f} %")
    for p in ("sostenidas","escalera"):
        d=R["desacuerdo"][80][0].astype(float)-R[p][80][0]; print(f"  desacuerdo menos {p}, N=80: {100*d.mean():+.1f} ± {196*d.std()/M**.5:.1f} puntos")
    r=corre("desacuerdo",True); r2=corre("sostenidas",True); print(f"  VERDAD FUERA de las tres (tanh 1,6x): con N=80 declara una ley (falsa) con peso > 0,95 el {100*r[80][1].mean():.0f} % (desacuerdo) y el {100*r2[80][1].mean():.0f} % (sostenidas)")
