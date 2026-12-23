"""Refutacion 5: el aviso «prueba F con diccionario ancho» se probo con 8 leyes que ese mismo diccionario contiene (x*u, retardo 3, deriva) o aproxima (polinomios en x).
Aqui: mismo diccionario y mismo umbral, leyes que NO contiene; y ruidos raros con la ley bien puesta (falsos avisos). Codigo propio."""
import numpy as np, itertools, sys
from scipy import stats
np.seterr(all="ignore")
def base(x,q): return .3*x+.2*q+.3*np.sin(x)
LEY={"(control) ley correcta":lambda h,u,t:0.,
 "(en el diccionario) producto x*u":lambda h,u,t:.15*h[-1]*u[t],
 "entrada anterior 0,2*u(t-1)":lambda h,u,t:.2*(u[t-1] if t else 0),
 "retardo 6: 0,2*x(t-5)":lambda h,u,t:.2*(h[-6] if len(h)>5 else 0),
 "coseno del previo 0,2*cos(3 previo)":lambda h,u,t:.2*np.cos(3*h[-2]),
 "entrada saturada 0,2*sen(3u)":lambda h,u,t:.2*np.sin(3*u[t]),
 "ciclo de 12 pasos, 0,1":lambda h,u,t:.1*np.sin(2*np.pi*t/12),
 "triple producto 0,15*x*previo*u":lambda h,u,t:.15*h[-1]*h[-2]*u[t],
 "salto raro: +0,3 si x>1,5":lambda h,u,t:.3*(h[-1]>1.5),
 "producto con retardo 0,15*x(t-2)*u":lambda h,u,t:.15*(h[-3] if len(h)>2 else 0)*u[t]}
def serie(f,U,s,g,tipo="normal",n=300):
    u=U*g.uniform(-1,1,n); h=[0.,0.]; e=g.normal(size=n)
    if tipo=="t3": e=g.standard_t(3,n)/3**.5
    if tipo=="correlado":
        for t in range(1,n): e[t]=.3*e[t-1]+.91**.5*e[t]
    for t in range(n):
        w=s*e[t]*(1 if tipo!="crece con |x|" else (.3+1.2*abs(h[-1])/U)); h.append(base(h[-1],h[-2])+f(h,u,t)+u[t]+w)
    return np.array(h),u
def res(Q,y): r=y-Q@(Q.T@y); return r-Q@(Q.T@r)
def aviso(x,u):
    p,q,y=x[1:-1],x[:-2],x[2:]; n=len(y); X=np.stack([p,q,np.sin(p),p**3,p*p,u,np.ones(n)],1); X=X/np.linalg.norm(X,axis=0); me=None
    R=np.linalg.qr(np.c_[X,y],mode="r"); A,z=R[:,:-1],R[:,-1]                       # comprimido 8x8
    for k in range(1,8):
        for S in itertools.combinations(range(7),k):
            w=np.linalg.lstsq(A[:,S],z,rcond=None)[0]; e=z-A[:,S]@w; b=n*np.log(e@e/n)+k*np.log(n)
            if me is None or b<me[0]: me=(b,S)
    Q=np.linalg.qr(X[:,me[1]])[0]; r=res(Q,y); r1=np.r_[0,x[:-3]]; r2=np.r_[0,0,x[:-4]]; k_=np.abs(p).max(); t=np.linspace(-1,1,n)
    E=np.stack([np.polynomial.legendre.Legendre.basis(j)(p/k_) for j in range(1,9)]+[q,q*q,q**3,p*q,p*p*q,p*u,q*u,u*u,r1,r2,r1*p,t,t*p],1)
    E=E-Q@(Q.T@E); E=E/np.linalg.norm(E,axis=0); U_,sv,_=np.linalg.svd(E,full_matrices=False); W=U_[:,sv>1e-8*sv[0]]; k=W.shape[1]; a=((W.T@r)**2).sum(); gl=n-len(me[1])-k
    return stats.f.sf((a/k)/((r@r-a)/gl),k,gl)<.05/3, np.sqrt(r@r/(n-len(me[1])))
M=int(sys.argv[1]); print("% de avisos (300 pasos), y error/ruido de la ley elegida"); print(f"{'':42s} entrada ±1,5: ruido 1 %, 5 % | entrada ±0,3: ruido 1 %")
for nom,f in LEY.items():
    o=[]
    for U,s in ((1.5,.01),(1.5,.05),(.3,.01)):
        r=np.array([aviso(*serie(f,U,s,np.random.default_rng([5,m]))) for m in range(M)],float); o.append(f"{100*r[:,0].mean():4.0f} % (x{np.median(r[:,1])/s:.1f})")
    print(f"  {nom:40s} "+"  ".join(o),flush=True)
print("falsos avisos con la ley correcta y ruido raro (entrada ±1,5, ruido 5 %):")
for tipo in ("normal","t3","correlado","crece con |x|"):
    print(f"  {tipo}: {100*np.mean([aviso(*serie(LEY['(control) ley correcta'],1.5,.05,np.random.default_rng([6,m]),tipo))[0] for m in range(2*M)]):.1f} %")
