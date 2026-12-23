# (A) media: optimo exacto (programacion dinamica) frente a la regla de la derecha; (B) valor exacto con azar (LP) y cotas
import sys,time,itertools,math
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
t0=time.time()
def prep(n,w,k):
    m=w-k+1; N=3**n; P=[3**i for i in range(n)]
    dig=(np.arange(N)[:,None]//np.array(P))%3   # 0,1 valor; 2 sin leer
    und=np.zeros((N,n-w+1),bool)
    for s in range(n-w+1):
        a=dig[:,s:s+w]; und[:,s]=((a==1).sum(1)<k)&((a==0).sum(1)<m)
    return m,N,P,dig,und
def cert(n,w,k):
    m=w-k+1; C={}
    for x in itertools.product((0,1),repeat=n):
        T=set()
        for s in range(n-w+1):
            u=sum(x[s:s+w]); g,need=(1,k) if u>=k else (0,m)
            for i in range(s+w-1,s-1,-1):
                if sum(1 for j in T if s<=j<s+w and x[j]==g)>=need: break
                if x[i]==g: T.add(i)
        C[x]=len(T)
    return C
def G(n,w,k):
    d=max(k,w-k+1)-1; q,r=divmod(n-w,w+1); return d*(1+q)+min(d,max(0,r-2))
def L(n,w,k):
    k=min(k,w-k+1); d=w-k
    return max(((n+k)//(w+a))*d*a/(a+1) for a in range(1,k+1))
def media(n,w,k,ps):
    m,N,P,dig,und=prep(n,w,k); out=[]
    dn=(~und.any(1)).tolist(); D=dig.tolist(); f=und.argmax(1).tolist()
    for p in ps:
        V=[0.]*N; R=[0.]*N; q=1-p
        for s in range(N):     # leer reduce el indice
            if dn[s]: continue
            b=9e9; rr=-1
            for i in range(n):
                if D[s][i]==2:
                    v=p*V[s-P[i]]+q*V[s-2*P[i]]
                    if v<b:b=v
                    if i<f[s]+w: rr=i
            V[s]=1+b; R[s]=1+p*R[s-P[rr]]+q*R[s-2*P[rr]]
        C=cert(n,w,k); ec=sum(c*p**sum(x)*q**(n-sum(x)) for x,c in C.items())
        out.append((p,V[N-1],R[N-1],ec))
    return out
def azar(n,w,k):
    m,N,P,dig,und=prep(n,w,k); dn=~und.any(1); C=cert(n,w,k)
    var=[(s,i) for s in range(N) if not dn[s] for i in range(n) if dig[s,i]==2]
    nv=len(var); r=[];c=[];v=[]
    for j,(s,i) in enumerate(var):
        r.append(s);c.append(j);v.append(1.)            # salida
        for b in (1,2):
            t=s-b*P[i]
            if not dn[t]: r.append(t);c.append(j);v.append(-1.)
    A=coo_matrix((v,(r,c)),shape=(N,nv+1)).tocsr()[np.where(~dn)[0]]
    be=np.zeros(N); be[N-1]=1; be=be[~dn]
    X=list(C); r=[];c=[];v=[]
    va=np.array([s for s,_ in var])
    for e,x in enumerate(X):
        ok=((dig[va]==2)|(dig[va]==np.array(x))).all(1).nonzero()[0]
        r+= [e]*(len(ok)+1); c+=ok.tolist()+[nv]; v+=[1.]*len(ok)+[-1.]
    U=coo_matrix((v,(r,c)),shape=(len(X),nv+1)).tocsr()
    z=linprog(np.r_[np.zeros(nv),1],A_ub=U,b_ub=[C[x] for x in X],A_eq=A,b_eq=be,bounds=[(0,None)]*nv+[(None,None)],method='highs')
    return z.fun
if __name__=="__main__":
    if sys.argv[1]=="media":
        for n in range(3,9):
            for w in range(3,n+1):
                for k in range(2,(w+1)//2+1):
                    if time.time()-t0>50: sys.exit("corte")
                    for p,V,R,e in media(n,w,k,(.5,.2,.8) if n<8 else (.5,)):
                        print(f"n{n} w{w} k{k} p{p} opt {V:.6f} regla {R:.6f} dif {R-V:.2e} C {e:.4f} exceso {V-e:.4f} G {G(n,w,k)}",flush=True)
    else:
        for n in range(3,9):
            for w in range(3,n+1):
                for k in range(2,(w+1)//2+1):
                    if time.time()-t0>40: sys.exit("corte")
                    z=azar(n,w,k); print(f"n{n} w{w} k{k} azar {z:.5f} inf {L(n,w,k):.5f} det {G(n,w,k)} cociente {z/G(n,w,k):.4f} t{time.time()-t0:.0f}",flush=True)
