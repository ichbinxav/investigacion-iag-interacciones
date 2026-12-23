"""Refutacion 7. Codigo propio. a) nº de experimentos seno/cubica por simulacion directa; b) criterio aprendido frente a GreedyDual y LRU en varias trazas"""
import numpy as np, sys, random
from collections import OrderedDict
np.seterr(all="ignore")
if sys.argv[1]=="seno":
    g=np.random.default_rng(1); b,s=.2,.01
    def acierto(dis,n,M=4000):
        ok=0
        for _ in range(M):
            k=g.integers(2); x=dis(n); y=b*(np.sin(x) if k==0 else x-x**3/6)+s*g.normal(size=n); r=[]
            for f in (np.sin,lambda z:z**3):
                Q=np.linalg.qr(np.stack([x,f(x)],1))[0]; e=y-Q@(Q.T@y); r.append(e@e)
            ok+= (.5 if abs(r[0]-r[1])<1e-14 else (r[1]<r[0])==k)
        return 100*ok/M
    opt=lambda A:(lambda n: g.permutation(np.resize(np.repeat(A*np.array([.304,.803,1.]),np.maximum(1,np.round(np.array([.41,.396,.194])*n)).astype(int)),n)))
    uni=lambda A:(lambda n: g.uniform(-A,A,n))
    print("objetivo 95 % de acierto con los n del revisor (b=0,2, ruido 0,01):")
    for A,no,nu in ((2.,137,353),(3.,4,10)): print(f"  ±{A:g}: optimo n={no}: {acierto(opt(A),no):.1f} % | azar n={nu}: {acierto(uni(A),nu):.1f} % | azar con n={no}: {acierto(uni(A),no):.1f} %")
    # con 4 experimentos el reparto importa: hacen falta los tres puntos distintos
    for p in ([.889,2.385,3.,.889],[.889,2.385,3.,2.385],[.889,2.385,3.,3.]): print("  ±3, 4 experimentos en",p,f": {acierto(lambda n: np.array(p),4):.1f} %")
    z,w=np.polynomial.legendre.leggauss(60); w=w/2
    for A in (.5,1,2,3):
        x=A*z; X=np.stack([x,x**3],1)*np.sqrt(w)[:,None]; y=np.sin(x)*np.sqrt(w); d=np.linalg.norm(y-X@np.linalg.lstsq(X,y,rcond=None)[0]); print(f"  regla 3,19e-4*A^5 en A={A}: {3.19e-4*A**5:.3e}, exacto {d:.3e}; la regla pide {100*((d/(3.19e-4*A**5))**2-1):+.0f} % de datos de error")
else:
    C=60
    def traza(R,n,modo,U=1500):
        cos=[R.choice((5,10,20,60,150)) for _ in range(3*U)]; exp=.8 if modo!="plana" else .4; w=[1/(i+1)**exp for i in range(U)]; per=list(range(U)); R.shuffle(per); T=[]
        ks=R.choices(range(U),w,k=n+4000)
        for i,k in enumerate(ks):
            z=per[k]
            if modo=="deriva": z=(z+(i//2000)*400)%U
            if modo=="rafagas" and T and R.random()<.4: z=T[-R.randint(1,min(40,len(T)))][0]
            T.append((z,cos[z]))
        return T[:4000],T[4000:]
    def corre(T,a,b,g):
        M={}; tot=0
        for i,(k,c) in enumerate(T):
            if k in M: M[k][0]+=1; M[k][1]=i; continue
            tot+=c
            if len(M)>=C: del M[min(M,key=lambda z:M[z][0]**a*M[z][2]**b/(i-M[z][1])**g)]
            M[k]=[1,i,c]
        return tot
    def gd(T):
        M={}; F={}; L=0; tot=0
        for k,c in T:
            if k in M: F[k]+=1; M[k]=L+F[k]*c; continue
            tot+=c
            if len(M)>=C: q=min(M,key=M.get); L=M.pop(q)
            F[k]=1; M[k]=L+c
        return tot
    CR=[(a,b,g) for a in (0,1) for b in (0,1) for g in (0,.5,1,2)]
    for modo in ("estable","deriva","plana","rafagas"):
        r=[]
        for s in range(5):
            E,T=traza(random.Random(300+s),16000,modo); j=min(CR,key=lambda c:corre(E,*c)); l=corre(T,0,0,1); r.append((corre(T,*j)/l-1,gd(T)/l-1))
        r=100*np.array(r); print(f"  {modo:8s}: elegido entre 16 {r[:,0].mean():+.1f} %, GreedyDual sin aprender {r[:,1].mean():+.1f} % frente a LRU (diferencia {(r[:,0]-r[:,1]).mean():+.1f} ± {r[:,0].__sub__(r[:,1]).std()/5**.5:.1f})",flush=True)
