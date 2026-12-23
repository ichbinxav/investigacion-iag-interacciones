"""Votos: ventaja que depende de la clase que va ganando y de si ha habido discrepancia. Solo desarrollo."""
from comun import *
TMAX=64
def matriz(ad,casos):
    n=len(casos); M=np.zeros((n,TMAX),int);L=np.zeros((n,TMAX),int);S=np.zeros((n,TMAX),int);F=np.zeros((n,TMAX),bool);U=np.zeros(n,int)
    for r,i in enumerate(casos):
        c=np.zeros(10,int); g=ad.gana[i]; v=ad.v[i][:TMAX]; U[r]=len(v)-1; w=np.zeros(10,bool); w[g]=True
        for t,k in enumerate(v):
            c[k]+=1; o=np.sort(c); a=int(c.argmax()); M[r,t]=o[-1]-o[-2]; L[r,t]=a; S[r,t]=min(o[-2],1); F[r,t]=not w[a]
    return M,L,S,F,U
def corre(TB,A):                                    # TB[clase, hubo discrepancia] = ventaja exigida
    M,L,S,F,U=A; st=M>=TB[L,S]; i=np.arange(len(U)); st[i,U]=True; st&=np.arange(TMAX)[None]<=U[:,None]; t=st.argmax(1); return t+1.,F[i,t].astype(float)
def parte(A,i): return tuple(a[i] for a in A)
def ajusta(A,lam,modo,ini=3,alfa=0.):
    TB=np.full((10,2),ini); grupos={'clase':[(c,slice(None)) for c in range(10)],'clase+disc':[(c,d) for c in range(10) for d in (0,1)],'disc':[(slice(None),0),(slice(None),1)]}[modo]
    def J(T): c,f=corre(T,A); return c.mean()+lam*f.mean()
    b=J(TB)
    for v in range(4):
        cam=False
        for g in grupos:
            for m in range(1,7):
                T=TB.copy(); T[g]=m; j=J(T)
                if j<b-1e-12: b,TB,cam=j,T,True
        if not cam: break
    return TB
if __name__=='__main__':
    import time; t0=time.time()
    ad=B.app('votos'); D,_=B.reparto('votos',ad); A=matriz(ad,D); n=len(D)
    for a in (2,3,4):
        for b in range(a,6):
            T=np.array([[a,b]]*10); c,f=corre(T,A); print('sin discrepancia',a,'con',b,round(c.mean(),3),int(f.sum()),f'{100*f.mean():.2f}%')
    LAM=[60,100,150,200,300,400,600,900,1500]; rng=np.random.default_rng(5); ac={}
    for rep in range(2):
        p=rng.permutation(n); h=n//2
        for a,b in ((p[:h],p[h:]),(p[h:],p[:h])):
            for modo in ('clase','clase+disc','disc'):
                for lam in LAM: c,f=corre(ajusta(parte(A,a),lam,modo),parte(A,b)); ac.setdefault((modo,lam),[]).append((c.mean(),f.mean()))
        print(rep,round(time.time()-t0),flush=True)
    for m in ('clase','clase+disc','disc'): print(m,' '.join('%d:%.2f/%.2f%%'%(l,*(np.mean(ac[m,l],0)*[1,100])) for l in LAM))
