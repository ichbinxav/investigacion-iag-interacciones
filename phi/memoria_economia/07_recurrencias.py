"""PHI-34/36: recurrencias s_t = sum u_j a_j^t. Exacto mod p, nº de componentes desconocido, y con ruido (reales).
Parametros MIOS salvo k=2, 4 observaciones y 200 casos."""
import numpy as np, random, time, warnings
from scipy.optimize import least_squares
warnings.filterwarnings("ignore")
def bm(s,p):
    """Berlekamp-Massey mod p. Devuelve c con s_t = sum c_i s_{t-1-i}."""
    C=[1];B=[1];L=0;m=1;b=1
    for n in range(len(s)):
        d=s[n]%p
        for i in range(1,L+1): d=(d+C[i]*s[n-i])%p
        if d==0: m+=1; continue
        T=C[:]; k=d*pow(b,-1,p)%p; C+= [0]*(len(B)+m-len(C))
        for i,v in enumerate(B): C[i+m]=(C[i+m]-k*v)%p
        if 2*L<=n: L=n+1-L;B=T;b=d;m=1
        else: m+=1
    C+=[0]*(L+1-len(C)); return [(-x)%p for x in C[1:L+1]],L
def caso(k,p,r):
    a=r.sample(range(1,p),k); u=[r.randrange(1,p) for _ in a]
    return lambda t: sum(x*pow(y,t,p) for x,y in zip(u,a))%p
def sigue(s,c,p,n):
    s=list(s)
    while len(s)<n: s.append(sum(ci*s[-1-i] for i,ci in enumerate(c))%p)
    return s
print("== A. Exacto mod p: k=2 y 4 observaciones, 200 casos, prediccion hasta t=60")
for p in (31,1009,10007):
    r=random.Random(1); ok=0
    for _ in range(200):
        f=caso(2,p,r); c,L=bm([f(t) for t in range(4)],p); ok+=sigue([f(t) for t in range(4)],c,p,60)==[f(t) for t in range(60)]
    print(f"   p={p}: {ok}/200")
print("== B. k DESCONOCIDO: se acepta 'k<=2' si las observaciones extra concuerdan. % de aceptaciones FALSAS segun la verdad")
print("   (con 3 componentes basta 1 extra: el determinante de Hankel 3x3 es prod(u)*Vandermonde^2, nunca 0)")
for p in (7,31,1009):
    for verdad in (3,4,5,"arbitraria"):
        r=random.Random(2); fila=[]
        for extra in (0,1,2,3):
            mal=0
            for _ in range(3000):
                f=caso(verdad,p,r) if verdad!="arbitraria" else (lambda t,q=[r.randrange(p) for _ in range(8)]:q[t])
                s=[f(t) for t in range(4+extra)]; c,L=bm(s[:4],p); mal+= (L<=2 and sigue(s[:4],c,p,4+extra)==s)
            fila.append(f"+{extra}: {100*mal/3000:.2f}%")
        print(f"   p={p} verdad={verdad}: "+"  ".join(fila))
print("== C. Reales con ruido. a_j en [0.80,1.02], separados >=0.05; error relativo mediano al predecir 10 pasos mas alla de los datos")
def pencil(y,k):
    N=len(y); L=N//2; Y=np.array([y[i:i+L+1] for i in range(N-L)]); U,S,V=np.linalg.svd(Y,full_matrices=False); V=V[:k]
    z=np.linalg.eigvals(np.linalg.pinv(V[:,:-1].T)@V[:,1:].T); return z,S
def ajusta(y,z):
    t=np.arange(len(y)); A=z[None,:]**t[:,None]; u=np.linalg.lstsq(A,y.astype(complex),rcond=None)[0]; return u
def pred(z,u,T): return ((z[None,:]**T[:,None])@u).real
def prony(y,k):
    N=len(y); A=np.array([y[i:i+k] for i in range(N-k)]); c=np.linalg.lstsq(A,-y[k:],rcond=None)[0]
    z=np.roots(np.r_[1,c[::-1]]).astype(complex); return z
def nls(y,z):
    t=np.arange(len(y)); z0=np.clip(z.real,0.3,1.1)
    if abs(z0[0]-z0[-1])<1e-3 and len(z0)>1: z0=z0+np.linspace(-.02,.02,len(z0))
    def r(v):
        A=v[None,:]**t[:,None]; u=np.linalg.lstsq(A,y,rcond=None)[0]; return A@u-y
    return least_squares(r,z0,bounds=(0.2,1.2),max_nfev=60).x.astype(complex)
def bic(y,K=4):
    N=len(y); m=None
    for k in range(1,min(K,(N-1)//2)+1):
        z,_=pencil(y,k); u=ajusta(y,z); e=y-pred(z,u,np.arange(N)); s=N*np.log(np.mean(e**2)+1e-26)+2*k*np.log(N)
        if m is None or s<m[0]: m=(s,k,z)
    return m[1],m[2]
def casoR(g,k):
    while True:
        a=np.sort(g.uniform(.80,1.02,k))
        if k==1 or np.diff(a).min()>=.05: break
    return a.astype(complex),g.uniform(1,3,k)*g.choice([-1,1],k)
t0=time.time()
for N in (4,8,16,32,64):
    for s in (0,1e-6,1e-4,1e-2):
        g=np.random.default_rng(3); E={"Prony":[], "pencil k=2":[], "NLS k=2":[], "pencil k por BIC":[]}; kok=0; M=100
        for _ in range(M):
            a,u=casoR(g,2); t=np.arange(N); T=np.arange(N,N+10); lim=pred(a,u,t); y=lim+s*np.sqrt(np.mean(lim**2))*g.normal(size=N); v=pred(a,u,T); esc=np.sqrt(np.mean(np.r_[lim,v]**2))
            def err(z): return np.sqrt(np.mean((pred(z,ajusta(y,z),T)-v)**2))/esc
            E["Prony"].append(err(prony(y,2))); zp=pencil(y,2)[0]; E["pencil k=2"].append(err(zp))
            if N<=64: E["NLS k=2"].append(err(nls(y,zp)))
            if N>=6: k,z=bic(y); kok+=k==2; E["pencil k por BIC"].append(err(z))
        print(f"   N={N:2d} ruido={s:7.0e} | "+" | ".join(f"{k}: {np.median(v):.1e}" for k,v in E.items() if v)+(f" | acierta k: {100*kok/M:.0f}%" if N>=6 else ""),flush=True)
print("segundos",round(time.time()-t0,1))
