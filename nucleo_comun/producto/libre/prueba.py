import json, itertools, time
from math import comb, log, ceil
import numpy as np
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
t0=time.time(); R={"A":[], "B":[]}
def guarda(): json.dump(R,open("resultados.json","w"),indent=1)
# ---------- A: todos los conjuntos resolubles por un árbol de c lecturas (sin errores)
def maximales(s):
    s=sorted(s,key=lambda m:-bin(m).count("1")); r=[]
    for m in s:
        if not any(m&q==m for q in r): r.append(m)
    return r
def arboles(n,f,c):
    memo={}
    def g(cubo,k):                      # cubo: tupla con 0,1,None
        if (cubo,k) in memo: return memo[cubo,k]
        xs=[x for x in range(2**n) if all(v is None or (x>>i&1)==v for i,v in enumerate(cubo))]
        if len({f[x] for x in xs})==1: r=[sum(1<<x for x in xs)]
        elif k==0: r=[0]
        else:
            r=set()
            for i in range(n):
                if cubo[i] is None:
                    a=g(cubo[:i]+(0,)+cubo[i+1:],k-1); b=g(cubo[:i]+(1,)+cubo[i+1:],k-1)
                    r|={p|q for p in a for q in b}
            r=maximales(r)
        memo[cubo,k]=r; return r
    return g((None,)*n,c)
def vK(n,f,c):
    T=arboles(n,f,c); M=np.array([[m>>x&1 for m in T] for x in range(2**n)],float)
    if (M.sum(1)==0).any(): return 0.0,None
    # v = 1/(cubrimiento fraccionario)
    s=linprog(np.ones(len(T)),A_ub=-M,b_ub=-np.ones(2**n)); 
    z=milp(np.ones(len(T)),constraints=LinearConstraint(M,1,np.inf),integrality=np.ones(len(T)),bounds=Bounds(0,1))
    return 1/s.fun, round(z.fun)
def anota(nombre,n,f,c,formula=None):
    v,K=vK(n,f,c); X=2**n
    ok = K is None or (1/v<=K+1e-7 and K<=max(1,ceil(X and log(X)/v-1e-9)))
    if formula is not None: ok = ok and abs(v-formula)<1e-7
    R["A"].append(dict(caso=nombre,c=c,v=v,K=K,formula=formula,ok=bool(ok))); return ok
for n in (3,5):
    m=n//2; f=[int(bin(x).count("1")>m) for x in range(2**n)]
    for c in range(m+1,n+1): anota(f"mayoria{n}",n,f,c,comb(c,m+1)/comb(n,m+1))
f=[int((x&3)>0 and (x>>2)>0) for x in range(16)]
for c in (1,2,3,4): anota("Y de O 2x2",4,f,c)
f=[bin(x).count("1")&1 for x in range(16)]
for c in (3,4): anota("paridad4",4,f,c)
mal=0; tot=0; sinpista=0
for F in range(1,255):
    f=[F>>x&1 for x in range(8)]
    for c in (1,2,3):
        v,K=vK(3,f,c); tot+=1
        if K is None: sinpista+=1
        elif not(1/v<=K+1e-7 and K<=max(1,ceil(log(8)/v-1e-9))): mal+=1
R["A"].append(dict(caso="254 funciones de 3 bits, c=1..3",total=tot,imposibles=sinpista,mal=mal)); guarda()
for r in R["A"]: print(r)
# ---------- B
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
D=load_digits(); X=D.data.astype(int); Y=D.target
p=np.random.default_rng(0).permutation(len(X)); tr,aj,ex=p[:600],p[600:1200],p[1200:]
def lecturas(G,need,pi):                # G ganancias hacia la respuesta verdadera
    return (np.cumsum(G[:,pi],1)<need[:,None]).sum(1)+1
for d in range(10):
    m=LogisticRegression(C=0.01,max_iter=500).fit(X[tr],Y[tr]==d)
    a=np.rint(m.coef_[0]*1000).astype(int); th=-int(np.rint(m.intercept_[0]*1000))
    lo=np.minimum(0,16*a); hi=np.maximum(0,16*a)
    def prep(I):
        A=X[I]*a; y=A.sum(1)>=th
        Gs,Gn=A-lo,hi-A; ns=th-lo.sum(); nn=hi.sum()-th+1    # basta: suma>=ns (sí) o >=nn (no)
        return y,Gs,Gn,ns,nn,np.where(y[:,None],Gs,Gn),np.where(y,ns,nn)
    ya,Gsa,Gna,ns,nn,Ga,na=prep(aj); ye,Gse,Gne,_,_,Ge,ne=prep(ex)
    peso=np.argsort(-abs(a),kind="stable")
    os_=np.argsort(-Gsa[ya].mean(0),kind="stable"); on=np.argsort(-Gna[~ya].mean(0),kind="stable")
    cand=[peso,os_,on]+[o for o in np.argsort(-Ga,1,kind="stable")]
    L=np.stack([lecturas(Ga,na,o) for o in cand],1).astype(float)
    mu=X[aj].mean(0)*a
    def adivina(I,Gs,Gn):               # el lector predice la respuesta y elige el orden
        N=len(I); leido=np.zeros((N,64),bool); est=np.full(N,mu.sum()); s=np.zeros(N); q=np.zeros(N); r=np.zeros(N,int); viva=np.ones(N,bool)
        rs=np.argsort(os_); rn=np.argsort(on); A=X[I]*a
        for t in range(64):
            rk=np.where((est>=th)[:,None],rs,rn)+1000*leido; i=rk.argmin(1); j=np.arange(N)
            leido[j,i]=True; est+=A[j,i]-mu[i]; s+=Gs[j,i]; q+=Gn[j,i]; r+=viva; viva&=~((s>=ns)|(q>=nn))
        return r
    unico=int(L.mean(0).argmin())
    aju={"peso":L[:,0].mean(),"unico":L[:,unico].mean(),"adivina":adivina(aj,Gsa,Gna).mean()}
    exa={"peso":lecturas(Ge,ne,peso).mean(),"unico":lecturas(Ge,ne,cand[unico]).mean(),"adivina":adivina(ex,Gse,Gne).mean()}
    riv=min(aju,key=aju.get)
    # diccionario voraz de 2^h órdenes
    sel=[unico]; best=L[:,unico].copy()
    while len(sel)<64:
        k=int(np.minimum(L,best[:,None]).mean(0).argmin()); sel.append(k); best=np.minimum(best,L[:,k])
    LE=np.stack([lecturas(Ge,ne,cand[k]) for k in sel],1)
    ba=[5*L[:,sel[:2**h]].min(1).mean()+h for h in range(7)]; be=[5*LE[:,:2**h].min(1).mean()+h for h in range(7)]
    h=int(np.argmin(ba))
    suelo=((np.cumsum(-np.sort(-Ge,1),1)<ne[:,None]).sum(1)+1).mean()
    r=dict(d=d,rival=riv,rivales=exa,bits_rival=5*exa[riv],h=h,bits_pista=be[h],curva=be,suelo_lecturas=suelo,
           ahorro=1-be[h]/(5*exa[riv]),acierto=float((ye==(Y[ex]==d)).mean()),frac_si=float(ye.mean()),
           un_bit_respuesta=float(np.where(ye,lecturas(Ge,ne,os_),lecturas(Ge,ne,on)).mean()))
    R["B"].append(r); guarda(); print({k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items() if k!="curva"}, [round(z,1) for z in be])
print("tareas con >=20 %:",sum(r["ahorro"]>=.2 for r in R["B"]),"segundos",round(time.time()-t0,1))
