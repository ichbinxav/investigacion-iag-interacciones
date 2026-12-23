"""Busqueda de la palabra mas corta que obliga a contar hasta n, dando por conocido que - baja una casilla. adv(w,n) decide de forma exhaustiva si queda una trampa; busca/cegis solo da cotas por arriba. corre() es exacta sin haz."""
import numpy as np, sys, time
from numba import njit
sys.setrecursionlimit(10000)
@njit
def adv(w,n):
    "w: +1/-1. busca f trampa que reproduce todos los ceros; devuelve (hay, f, nodos)"
    T=len(w); f=-np.ones(n+1,np.int64); st=np.zeros(T+1,np.int64); asg=-np.ones(T,np.int64); nx=np.zeros(T,np.int64)
    H=np.zeros(T+1,np.int64)
    for t in range(T): H[t+1]=H[t]+w[t]
    t=0; nod=0; back=False
    while True:
        if not back:
            if t==T:
                tr=False
                for h in range(n):
                    if f[h]!=h+1: tr=True
                if tr: return 1,f,nod
                back=True; continue
            nod+=1
            if nod>30000000: return -1,f,nod
            s=st[t]
            if w[t]<0: q=s-1; asg[t]=-1
            elif f[s]>=0: q=f[s]; asg[t]=-1
            else:
                asg[t]=s; q=n if H[t+1]>0 else 0; f[s]=q; nx[t]=q
            if q<0 or (q==0)!=(H[t+1]==0): back=True; t+=0
            else: st[t+1]=q; t+=1; continue
            # fallo en paso t
            if asg[t]<0: t-=1
        # retroceso: buscar asignacion modificable en t
        while t>=0 and asg[t]<0: t-=1
        if t<0: return 0,f,nod
        s=asg[t]; q=nx[t]-1
        if q<=0 : f[s]=-1; asg[t]=-1; t-=1; back=True; continue
        f[s]=q; nx[t]=q; st[t+1]=q; t+=1; back=False
def W(s): return np.array([1 if c=='+' else -1 for c in s])
def busca(C,n,haz,tope):
    N=len(C); idx=np.arange(N); fr=[('',0,np.zeros(N,np.int16))]
    for L in range(1,tope):
        nu={}
        for w,h,z in fr:
            for c in '+-':
                if c=='+' and h==n or c=='-' and h==0: continue
                v=z>=0; y=np.where(v,C[idx,np.maximum(z,0)] if c=='+' else z-1,-1).astype(np.int16)
                k=h+(1 if c=='+' else -1); y[(y==0)!=(k==0)]=-1; a=int((y>=0).sum())
                if a==0: return w+c
                b=(k,y.tobytes())
                if b not in nu: nu[b]=(a,w+c,k,y)
        fr=[t[1:] for t in sorted(nu.values(),key=lambda t:t[0])[:haz]]
def cegis(n,haz,seg):
    t0=time.time(); r=np.random.default_rng(0); C=[]
    for _ in range(300):
        f=np.arange(1,n+2); f[n]=r.integers(0,n+1)
        for _ in range(r.integers(1,3)): f[r.integers(0,n)]=r.integers(1,n+1)
        if (f[:n]!=np.arange(1,n+1)).any(): C.append(f)
    it=0
    while time.time()-t0<seg:
        w=busca(np.array(C),n,haz,40*n); hay,f,nod=adv(W(w),n); it+=1
        if hay==0: return len(w),w,it,'ok'
        f=f.copy(); 
        for _ in range(4):
            g=np.where(f<0,r.integers(1,n+1,n+1),f)
            if (g[:n]!=np.arange(1,n+1)).any(): C.append(g)
    return len(w),w,it,'sin acabar'
if __name__=='__main__':
    for n,h,s in ((2,3000,5),(3,3000,5),(4,1000,8),(5,250,12)): print(n,cegis(n,h,s),flush=True)
def corre(n, haz=None, tope=60):
    K=n+1; F=np.array(np.meshgrid(*[np.arange(K)]*K,indexing='ij')).reshape(K,-1).T.astype(np.int8)
    good=(F[:,:n]==np.arange(1,K)).all(1); F=np.vstack([F[good][:1],F[~good]]); N=len(F); idx=np.arange(N)
    fr=[('',0,np.zeros(N,np.int8))]   # -1 muerto
    for L in range(1,tope):
        nu={}
        for w,h,z in fr:
            for c in '+-':
                if c=='+' and h==n or c=='-' and h==0: continue
                v=z>=0
                y=np.where(v,F[idx,np.maximum(z,0)] if c=='+' else z-1,-1).astype(np.int8)
                k=h+(1 if c=='+' else -1); y[(y==0)!=(k==0)]=-1
                a=int((y[1:]>=0).sum())
                if a==0: return L,w+c
                b=y.tobytes()
                if b not in nu: nu[b]=(a,w+c,k,y)
        fr=sorted(nu.values(),key=lambda t:t[0])
        if haz: fr=fr[:haz]
        fr=[t[1:] for t in fr]
    return None
if __name__ == '__main__': print('exactas', [corre(n) for n in (1, 2, 3, 4)])
