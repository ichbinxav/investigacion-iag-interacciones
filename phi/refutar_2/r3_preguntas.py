"""Refutacion 3: PHI-92/94. a) coste real de decidir con codigo compilado; b) ¿es el orden adaptativo lo mejor con 100 preguntas? Rival: preguntar AL AZAR y usar
un modelo bayesiano sencillo (proceso gaussiano sobre x,y, sin saber la forma) con la misma informacion previa (x, y, cota B). Codigo propio; datos sinteticos.
uso: r3_preguntas.py certificado | rival"""
import numpy as np, numba as nb, time, sys
np.seterr(all="ignore")
m=16; K=m*m; GX,GY=np.divmod(np.arange(K),m); POL=(GX[None]>=GX[:,None])&(GY[None]>=GY[:,None])   # politica (a,b) x celda
def genera(g,N,tipo,sup=None):
    x=g.integers(0,m,N); y=g.integers(0,m,N); B=g.gamma(2,1,N)
    t=-(x+y-15)/15*.6 if tipo=="lineal" else sup[x*m+y]
    return x*m+y,B*np.clip(t+g.normal(0,.6,N),-1,1),B
def superficie(g,l=5.,amp=.45):
    D=(GX[:,None]-GX)**2+(GY[:,None]-GY)**2; return np.linalg.cholesky(np.exp(-D/2/l**2)+1e-6*np.eye(K))@g.normal(size=K)*amp
@nb.njit
def cert(A,d,B,orden,parar):
    """orden vacio = adaptativo: k que maximiza B_k * (nº de vivas que difieren de la mejor provisional). Todo incremental. Devuelve consultas, actualizaciones, elegida"""
    K,n=A.shape; viva=np.ones(K,nb.boolean); nv=K; par=np.zeros(K); cnt=np.zeros(n); sin=np.ones(n,nb.boolean); hol=np.zeros(K); j=0; act=0
    for i in range(K):
        for k in range(n):
            cnt[k]+=A[i,k]
            if A[i,k]!=A[j,k]: hol[i]+=B[k]
    for q in range(n):
        if len(orden): k=orden[q]
        else:
            k=-1; me=-1.
            for r in range(n):
                if sin[r]:
                    v=B[r]*((nv-cnt[r]) if A[j,r] else cnt[r])
                    if v>me: me=v; k=r
        sin[k]=False; nj=-1
        for i in range(K):
            if viva[i]:
                act+=1
                if A[i,k]: par[i]+=d[k]
                if A[i,k]!=A[j,k]: hol[i]-=B[k]
                if nj<0 or par[i]<par[nj]: nj=i
        if nj!=j:
            j=nj
            for i in range(K):
                if viva[i]:
                    s=0.
                    for r in range(n):
                        if sin[r] and A[i,r]!=A[j,r]: s+=B[r]
                    hol[i]=s
        mx=0.
        for i in range(K):
            if viva[i]:
                if par[i]-par[j]-hol[i]>1e-9:
                    viva[i]=False; nv-=1
                    for r in range(n): cnt[r]-=A[i,r]
                elif hol[i]>mx: mx=hol[i]
        if q+1==parar or nv==1 or mx<=1e-9: break
    return q+1,act,j,sin
@nb.njit
def todo(A,d):
    K,n=A.shape; me=1e300; j=0
    for i in range(K):
        s=0.
        for k in range(n):
            if A[i,k]: s+=d[k]
        if s<me: me=s; j=i
    return j
VAC=np.empty(0,np.int64)
if sys.argv[1]=="certificado":
    for hol in (0,1,3):
        R=[]; T=[]
        for s in range(20):
            g=np.random.default_rng(900+s); c,d,B=genera(g,400,"lineal"); b=np.abs(d) if hol==0 else B*hol; A=POL[:,c].copy(); o=g.permutation(400)
            if s==0: cert(A,d,b,VAC,0); cert(A,d,b,o,0); todo(A,d)
            f=cert(A,d,b,o,0); a=cert(A,d,b,VAC,0); C=A@d; assert C[a[2]]<=C.min()+1e-7 and C[f[2]]<=C.min()+1e-7
            tt=[]
            for r in range(5):
                t=time.perf_counter(); cert(A,d,b,VAC,0); tt.append(time.perf_counter()-t); t=time.perf_counter(); todo(A,d); tt.append(time.perf_counter()-t)
            R.append((f[0],a[0],f[1],a[1])); T.append((np.median(tt[::2])*1e3,np.median(tt[1::2])*1e3))
        q=np.mean(R,0); t=np.median(T,0)
        print(f"cota {['exacta','ajustada','','3 veces holgada'][hol]:16s}: consultas fijo {q[0]:.0f}, adaptativo {q[1]:.0f}; actualiz. {q[2]:,.0f} / {q[3]:,.0f}; decidir {t[0]:.2f} ms compilado, exhaustivo {t[1]:.3f} ms -> compensa si una consulta cuesta > {(t[0]-t[1])/(400-q[1])*1e3:.1f} us",flush=True)
    print("documento: fijo 249, adaptativo 221; actualiz. 53.553 / 28.993")
else:
    n=100; L=[(l,np.exp(-((GX[:,None]-GX)**2+(GY[:,None]-GY)**2)/2/l**2)) for l in (3.,6.,12.)]
    def gp(c,z):
        """media posterior de d/B por celda; amplitud, ruido y longitud por verosimilitud marginal en una rejilla pequeña. Media constante cero"""
        me=None
        for l,Q in L:
            for a in (.1,.3,.6):
                for s in (.4,.6):
                    M=a*a*Q[np.ix_(c,c)]+s*s*np.eye(len(c)); H=np.linalg.cholesky(M); w=np.linalg.solve(H,z); v=-.5*w@w-np.log(np.diag(H)).sum()
                    if me is None or v>me[0]: me=(v,a*a*Q[:,c]@np.linalg.solve(H.T,w))
        return me[1]
    for tipo in (("lineal","superficie suave al azar")[int(sys.argv[3])],):
        res={}; tg=[]
        for s in range(int(sys.argv[2])):
            g=np.random.default_rng(7000+s); sup=None if tipo=="lineal" else superficie(g); c,d,B=genera(g,400,tipo,sup)
            c2,d2,_=genera(np.random.default_rng(50000+s if sup is not None else 1),60000,tipo,sup); P=POL@np.bincount(c2,d2,K); rec=P.max()-P.min(); per=lambda j: 100*(P[j]-P.min())/rec
            A=POL[:,c].copy(); o=g.permutation(400)[:n]; C=A@d
            res.setdefault("leer los 400 y sumar",[]).append(per(np.argmin(C)))
            ad=cert(A,d,B,VAC,n); res.setdefault("orden adaptativo, 100",[]).append(per(ad[2])); v=np.flatnonzero(~ad[3])
            res.setdefault("orden adaptativo 100 + solo el modelo",[]).append(per(np.argmin(POL@gp(c[v],d[v]/B[v]))))
            res.setdefault("al azar 100 y sumar",[]).append(per(np.argmin(A[:,o]@d[o])))
            t=time.perf_counter(); f=gp(c[o],d[o]/B[o]); e=f[c]*B; e[o]=d[o]; j=np.argmin(A@e); tg.append(time.perf_counter()-t); res.setdefault("al azar 100 + modelo gaussiano",[]).append(per(j))
            res.setdefault("al azar 100 + modelo, solo el modelo",[]).append(per(np.argmin(POL@f)))
            f=gp(c,d/B); res.setdefault("leer los 400 + modelo, solo el modelo",[]).append(per(np.argmin(POL@f)))
        print(tipo,"| perdida media en problemas nuevos, % del recorrido, ± error tipico;  ms del modelo",round(1e3*np.median(tg),1))
        a=np.array(res["orden adaptativo, 100"])
        for k,v in res.items(): v=np.array(v); print(f"   {k:40s} {v.mean():5.2f} ± {v.std()/len(v)**.5:.2f}   (menos adaptativo: {(v-a).mean():+.2f} ± {(v-a).std()/len(v)**.5:.2f})",flush=True)
