"""PHI-133/135: dimension oculta sin oraculo.
RECONSTRUCCION NUESTRA (dic-2026), NO es el programa original, que no existe.
Documento: 36 sistemas continuos, 216 experimentos por estrategia (6 por sistema), dimension 14/36 adaptativo y 12/36 al azar; error 0,01141 % y 0,01134 %.
Supuestos MIOS, fijados antes de ejecutar:
 S1 lineales estables, 1 entrada y 1 salida; dimension 1, 2 o 3 a partes iguales; polos reales uniformes en (-0,9, 0,9); B y C normales.
 S2 un experimento = 12 entradas en [-1,1] desde el reposo; se ven 12 salidas con ruido. S3 ruido relativo 1e-4, 1e-3 y 1e-2 (tres variantes).
 S4 aprendiz natural: regresion de y sobre sus retardos y los de u, ordenes 1-4, BIC = N log(MSE)+k log N (formula del documento).
 S5 adaptativo: 2 experimentos al azar y 4 elegidos entre 40 por el mayor desacuerdo entre los cuatro modelos.
Rivales: (a) maxima verosimilitud con el ruido en la SALIDA (OE) + BIC; (b) Hankel: valores singulares por encima del ruido;
 (c) OE con entradas de +-1, sin adaptar nada. Techo: distancia delta al mejor modelo con una dimension menos (Neyman-Pearson)."""
import sys, os, numpy as np
from scipy.optimize import least_squares
from scipy.stats import norm
T=12
def toe(u): return np.array([[u[t-k] if t>=k else 0. for k in range(len(u))] for t in range(len(u))])   # y_t = sum h_k u_{t-k}
def imp(a,b,n=T):
    h=np.zeros(n); d=len(a)
    for t in range(n):
        h[t]=b[t] if t<d else 0.
        for i in range(min(d,t)): h[t]+=a[i]*h[t-1-i]
    return h
def arx(U,Y,d):
    f=lambda Z,k: np.concatenate([np.r_[np.zeros(k),z[:T-k]] for z in Z]); X=np.stack([f(Y,i) for i in range(1,d+1)]+[f(U,i) for i in range(d)],1); y=np.concatenate(Y)
    w=np.linalg.lstsq(X,y,rcond=None)[0]; return w[:d],w[d:],np.mean((X@w-y)**2)
bic=lambda mse,d,N: N*np.log(mse)+2*d*np.log(N)
def aju_arx(U,Y): M=[arx(U,Y,d) for d in range(1,5)]; d=int(np.argmin([bic(m[2],i+1,T*len(U)) for i,m in enumerate(M)]))+1; return d,M
def fir(U,Y): X=np.concatenate([toe(u) for u in U]); y=np.concatenate(Y); Q,R=np.linalg.qr(X); h=np.linalg.solve(R,Q.T@y); return h,R,np.sum((y-X@h)**2)
def kung(h,d):
    n=T//2; H=np.array([[h[i+j] for j in range(n)] for i in range(n)]); u,s,v=np.linalg.svd(H); O=u[:,:d]*np.sqrt(s[:d]); A=np.linalg.pinv(O[:-1])@O[1:]; a=-np.poly(A)[1:].real
    return a,np.array([h[t]-sum(a[i]*h[t-1-i] for i in range(min(d,t))) for t in range(d)])
def oe(h,R,d,ini):
    """min ||R(h_modelo-h)||: exactamente el ajuste de salida, porque 12 pasos desde el reposo son un filtro de 12 pesos"""
    e=np.linalg.norm(R@h)/1e3+1e-300; mejor=(np.inf,None)
    for a,b in ini:
        p=np.r_[a,b]
        if not np.isfinite(p).all() or abs(p).max()>1e3: continue
        r=least_squares(lambda p:np.clip(R@(imp(p[:d],p[d:])-h)/e,-1e8,1e8),p,x_scale="jac",max_nfev=60); c=2*r.cost*e*e
        if c<mejor[0]: mejor=(c,(r.x[:d],r.x[d:]))
    return mejor
def aju_oe(U,Y,M):
    h,R,r0=fir(U,Y); L=[]; N=T*len(U)
    for d in range(1,5):
        ini=[M[d-1][:2],kung(h,d)]
        if L and L[-1][1] is not None: ini.append((np.r_[L[-1][1][0],0.],np.r_[L[-1][1][1],0.]))
        L.append(oe(h,R,d,ini))
    d=int(np.argmin([bic((r0+c)/N,i+1,N) for i,(c,_) in enumerate(L)]))+1; return d,L[d-1][1]
def hankel(U,Y,g):
    h,R,r0=fir(U,Y); s=np.sqrt(r0/(T*len(U)-T)); n=T//2; ix=np.add.outer(range(n),range(n)); Z=np.linalg.solve(R,g.normal(0,s,(T,200))).T
    return max(1,int((np.linalg.svd(h[ix],compute_uv=False)>np.quantile(np.linalg.svd(Z[:,ix],compute_uv=False)[:,0],.99)).sum()))
def uno(sem,ruido):
    g=np.random.default_rng([1330,sem]); d=1+sem%3; po=g.uniform(-.9,.9,d); w=g.normal(size=d)*g.normal(size=d); H=lambda n:(w*po**np.arange(n)[:,None]).sum(1); h=H(T)
    sig=ruido*np.std(np.concatenate([toe(g.uniform(-1,1,T))@h for _ in range(20)])); mide=lambda u:toe(u)@h+g.normal(0,sig,T); ut=g.uniform(-1,1,50); yt=np.convolve(ut,H(50))[:50]
    def err(m): e=np.convolve(ut,imp(*m,50))[:50]-yt; return 100*np.sqrt(np.mean(e**2))/np.std(yt)
    U=[g.uniform(-1,1,T) for _ in range(6)]; Y=[mide(u) for u in U]; dz,Mz=aju_arx(U,Y); Ua,Ya=U[:2],Y[:2]
    for _ in range(4):
        M=aju_arx(Ua,Ya)[1]; P=g.uniform(-1,1,(40,T)); I=np.array([imp(*m[:2]) for m in M]); k=int(np.argmax([np.var(I@toe(u).T,axis=0).sum() for u in P])); Ua=Ua+[P[k]]; Ya=Ya+[mide(P[k])]
    da,Ma=aju_arx(Ua,Ya); do,mo=aju_oe(U,Y,Mz); U1=[np.sign(u) for u in U]; Y1=[mide(u) for u in U1]; M1=aju_arx(U1,Y1)[1]; d1,m1=aju_oe(U1,Y1,M1); dh=hankel(U,Y,g); doa,_=aju_oe(Ua,Ya,Ma)
    delta=np.inf
    if d>1: R=fir(U,Y)[1]; delta=np.sqrt(oe(h,R,d-1,[kung(h,d-1),(np.poly(po[np.argsort(-abs(w))[:d-1]])[1:]*-1,h[:d-1])])[0])/sig
    return [d,da,dz,do,d1,dh,doa,err(Ma[da-1][:2]),err(Mz[dz-1][:2]),err(mo),err(m1),delta]
if __name__=="__main__":
    ruido=float(sys.argv[1]); N=144; import time; t0=time.time()      # reanudable: guarda cada sistema y para a los 50 s
    F=os.path.join(os.path.dirname(os.path.abspath(__file__)),f"datos_phi133_135_{ruido:g}.csv"); hechos=sum(1 for _ in open(F)) if os.path.exists(F) else 0
    for s in range(hechos,N):
        if time.time()-t0>48: print("van",s,"de",N); sys.exit()
        v=uno(s,ruido); open(F,"a").write(",".join(repr(float(x)) for x in v)+"\n")
    R=np.loadtxt(F,delimiter=","); d=R[:,0]; de=R[:,11]
    print(f"== ruido relativo {ruido:g}, {N} sistemas (documento: adaptativo 14/36, azar 12/36; decir siempre lo mismo acierta 12/36)")
    for k,(nom,e) in enumerate((("regresion+BIC adaptativo",7),("regresion+BIC al azar",8),("RIVAL OE+BIC al azar",9),("RIVAL OE+BIC entradas +-1",10),("RIVAL Hankel sobre ruido",0),("OE+BIC, datos del adaptativo",0)),1):
        ok=R[:,k]==d; t=ok.reshape(4,36).sum(1); print(f"  {nom:30s} aciertos {ok.sum()}/{N} = {36*ok.mean():.1f} de 36, tandas {t.tolist()}; por dimension {[int(ok[d==j].sum()) for j in (1,2,3)]} de 48; dice de mas {int((R[:,k]>d).sum())}, de menos {int((R[:,k]<d).sum())}"+(f"; error mediano {np.median(R[:,e]):.5f} %" if e else ""))
    q=de[d>1]; print(f"  de los 96 con dimension 2-3: delta<2 (ningun metodo distingue bien) {int((q<2).sum())}; delta<3 {int((q<3).sum())}. Error minimo de cualquier prueba entre las dos hipotesis, media de Phi(-delta/2) = {norm.cdf(-q/2).mean():.3f}")
    for a,b in ((0,3),(3,10),(10,1e99)): s=(de>=a)&(de<b)&(d>1); print(f"    delta en [{a},{b:g}): {int(s.sum())} sistemas; aciertan regresion azar {int((R[s,2]==d[s]).sum())}, OE {int((R[s,3]==d[s]).sum())}, Hankel {int((R[s,5]==d[s]).sum())}")
