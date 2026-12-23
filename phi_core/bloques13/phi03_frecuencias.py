"""PHI-03, aprendizaje de frecuencias. RECONSTRUCCION NUESTRA, no el programa original (no existe).
Lo unico que dice la historia: 6.360 consultas (aprendiendo) / 8.007 (adaptativas) / 28.259 (fijas).
SUPUESTOS MIOS, fijados antes de ejecutar:
 S1 Una tarea = averiguar cual de K=16 leyes conocidas es la activa con preguntas si/no. N=2000 tareas
    (deducido de las cifras: 8.007/2000 = 4,00 = log2 16; no hay otra prueba de ello).
 S2 Las leyes salen con frecuencia Zipf(s). Variante central s=1; ademas s=0; 0,5; 1,5; 2.
 S3 Fijas = preguntar las 15 siempre. Adaptativas = partir por la mitad sin mirar frecuencias. Aprendiendo = arbol con recuentos+1.
 S4 Mundo A: vale cualquier pregunta. Mundo B: solo 14 preguntas dadas, con respuestas al azar
    (el 14 tambien esta DEDUCIDO de la cifra, 28.259/2000 = 14,1: que "fijas" y "adaptativas" se parezcan al documento no confirma nada).
RIVALES: la bateria fija minima, preguntar por orden de frecuencia y el arbol OPTIMO que ya conoce las frecuencias.
DEMOSTRACION (para cualquier secuencia, sin suponer azar). Con q_t(i)=(n_i+1)/(t+K) y codigo de Shannon de largo <= 1+log2 1/q_t:
 prod_t q_t(x_t) = prod n_i! (K-1)!/(N+K-1)! = 1/[multinomial(n) * C(N+K-1,K-1)], y multinomial(n) <= 2^(N*H), H = entropia de los recuentos.
 Luego  consultas <= N*(H+1) + log2 C(N+K-1,K-1).  Aprender cuesta O(K log N) EN TOTAL, y nadie baja de N*H con un arbol fijo."""
import heapq, numpy as np
from math import lgamma, log, log2, ceil
from itertools import combinations
from numba import njit
K,N,SEM=16,2000,20
def huff(w):
    h=[(float(x),i,(i,)) for i,x in enumerate(w)]; heapq.heapify(h); L=[0]*len(w); c=len(w)
    while len(h)>1:
        a=heapq.heappop(h); b=heapq.heappop(h)
        for i in a[2]+b[2]: L[i]+=1
        heapq.heappush(h,(a[0]+b[0],c,a[2]+b[2])); c+=1
    return L
def zipf(s): p=np.arange(1,K+1.)**-s; return p/p.sum()
def aprende(X,dec=1.):
    n=np.ones(K); t=0
    for x in X: t+=huff(n)[x]; n=(n-1)*dec+1; n[x]+=1
    return t
def lista(X):
    n=np.zeros(K); t=0
    for x in X: r=int(np.flatnonzero(np.argsort(-n,kind='stable')==x)[0]); t+=min(r+1,K-1); n[x]+=1
    return t
def cota(X):
    c=np.bincount(X,minlength=K); m=len(X); H=-sum(v/m*log2(v/m) for v in c if v)
    return m*H, m*(H+1)+(lgamma(m+K)-lgamma(K)-lgamma(m+1))/log(2)
def shannon(X):
    n=np.ones(K); t=0
    for x in X: t+=ceil(-log2(n[x]/n.sum())-1e-12); n[x]+=1
    return t
print("MUNDO A: cualquier pregunta. Medias de",SEM,"semillas, 2000 tareas. Fijas=30.000 (las 15), bateria fija minima=8.000, adaptativas=8.000")
for s in (0,.5,1,1.5,2):
    R=[]; ok=True
    for k in range(SEM):
        r=np.random.default_rng(k); p=r.permutation(zipf(s)); X=r.choice(K,N,p=p); lo,up=cota(X); sh=shannon(X); ok&=sh<=up
        R.append((aprende(X),lista(X),int(np.array(huff(p))[X].sum()),lo,sh,up))
    a=np.mean(R,0); print(f" s={s}: aprende {a[0]:.0f} ({100*(a[0]/8000-1):+.1f} % contra adaptativas); por orden de frecuencia {a[1]:.0f}; optimo sabiendo frecuencias {a[2]:.0f}; suelo N*H {a[3]:.0f}; Shannon aprendido {a[4]:.0f} <= cota {a[5]:.0f}: {ok}",flush=True)
print("Cambio de frecuencias a mitad (s=1,5):")
R=[]
for k in range(SEM):
    r=np.random.default_rng(100+k); X=np.r_[r.choice(K,N//2,p=r.permutation(zipf(1.5))),r.choice(K,N//2,p=r.permutation(zipf(1.5)))]
    R.append((aprende(X),aprende(X,.98)))
print("  recuentos de siempre %.0f; olvidando un 2 %% por tarea %.0f; adaptativas 8000"%tuple(np.mean(R,0)))
@njit
def voraz(Q,w,x):                      # parte por la mitad el peso w; devuelve preguntas gastadas
    m,K=Q.shape; viva=np.ones(K,np.bool_); c=0
    while viva.sum()>1:
        T=0.
        for i in range(K):
            if viva[i]: T+=w[i]
        b=-1; bd=1e18
        for q in range(m):
            u=0.; k1=0; k0=0
            for i in range(K):
                if viva[i]:
                    if Q[q,i]: u+=w[i]; k1+=1
                    else: k0+=1
            if k1 and k0 and abs(2*u-T)<bd: bd=abs(2*u-T); b=q
        v=Q[b,x]; c+=1
        for i in range(K):
            if Q[b,i]!=v: viva[i]=False
    return c
@njit
def corre(Q,X,modo,p):
    n=np.ones(Q.shape[1]); t=0; u=n.copy()
    for x in X:
        t+=voraz(Q,u if modo==0 else (n if modo==1 else p),x); n[x]+=1
    return t
@njit
def optimo(QM,p):                      # programacion dinamica exacta sobre subconjuntos
    K=len(p); C=np.zeros(1<<K)
    for M in range(1,1<<K):
        if M&(M-1)==0: continue
        P=0.
        for i in range(K):
            if M>>i&1: P+=p[i]
        b=1e18
        for q in QM:
            a=M&q
            if a and a!=M: b=min(b,C[a]+C[M^a])
        C[M]=b+P
    return C[-1]
print("MUNDO B: solo 14 preguntas dadas")
for s in (0,1,1.5,2):
    R=[]; k=0; sem=200
    while k<SEM:
        r=np.random.default_rng(sem); sem+=1; Q=r.random((14,K))<.5
        if len({tuple(c) for c in Q.T})<K: continue
        k+=1; p=r.permutation(zipf(s)); X=r.choice(K,N,p=p)
        mn=next(j for j in range(4,15) if any(len(np.unique(Q[list(c)].T@(1<<np.arange(j))))==K for c in combinations(range(14),j)))
        R.append((14*N,mn*N,corre(Q,X,0,p),corre(Q,X,1,p),corre(Q,X,2,p),N*optimo(np.array([int((q*(1<<np.arange(K))).sum()) for q in Q]),p)))
    a=np.mean(R,0); print(" s=%g: todas %.0f; bateria minima %.0f; adaptativa %.0f; aprende %.0f; sabiendo frecuencias %.0f; optimo exacto (esperado) %.0f"%(s,*a),"| aprende contra adaptativa %+.1f %%, contra optimo %+.1f %%"%(100*(a[3]/a[2]-1),100*(a[3]/a[5]-1)),flush=True)
