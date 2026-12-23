"""PHI-92/94: certificado diferencial del documento, version INCREMENTAL (justa), con todos los costes. Datos sinteticos MIOS."""
import numpy as np, time, warnings
warnings.filterwarnings("ignore")
def datos(g,N,m=16):
    x=g.integers(0,m,N); y=g.integers(0,m,N); B=g.gamma(2,1,N)                  # cota conocida |d|<=B
    d=B*np.clip(-(x+y-(m-1))/(m-1)*.6+g.normal(0,.6,N),-1,1); return x,y,d,B     # beneficio crece con x+y
def usa(x,y,m=16):
    a,b=np.divmod(np.arange(m*m),m); return (x[None]>=a[:,None])&(y[None]>=b[:,None])
def suf_np(x,y,d,m=16):
    H=np.bincount(x*m+y,weights=d,minlength=m*m).reshape(m,m); return H[::-1,::-1].cumsum(0).cumsum(1)[::-1,::-1].ravel()

def cert(A,d,B,modo,g=None,traza=None):
    """Para i,j: L_ij = parcial_i - parcial_j - sum_no_visto |a_i-a_j| B. Se elimina i si L_ij>0. ops cuenta TODO (actualizar, elegir, cotas, contadores)."""
    K,n=A.shape; viva=np.arange(K); par=np.zeros(K); sin=np.ones(n,bool); act=ops=0; cnt=A.sum(0).astype(float); ops+=K*n
    perm=g.permutation(n) if modo=="fijo" else None; j=0; hol=(A!=A[j])@B; ops+=K*n; cambios=0
    for q in range(n):
        if modo=="fijo": k=perm[q]
        else:
            dis=np.where(A[j],len(viva)-cnt,cnt)*B; dis[~sin]=-1; k=int(np.argmax(dis)); ops+=n
        c=A[viva,k]; par[viva[c]]+=d[k]; hol[viva[c!=A[j,k]]]-=B[k]; sin[k]=False; act+=len(viva); ops+=2*len(viva)
        nj=viva[np.argmin(par[viva])]
        if nj!=j:
            j=nj; u=np.flatnonzero(sin); hol[viva]=(A[np.ix_(viva,u)]!=A[j,u])@B[u]; ops+=len(viva)*len(u); cambios+=1
        fuera=par[viva]-par[j]-hol[viva]>1e-9; ops+=len(viva)
        if fuera.any(): cnt-=A[viva[fuera]].sum(0); ops+=int(fuera.sum())*n; viva=viva[~fuera]
        if traza is not None: traza.append(j)
        if len(viva)==1 or hol[viva].max()<=1e-9: break
    return q+1,act,ops,viva[np.argmin(par[viva])]
print("documento: consultas 400/249/221; actualizaciones 102.400/53.553/28.993")
for estr in ("umbral","aleatoria"):
    for hol,nomb in ((None,"cota exacta |d|=B"),(1.,"cota ajustada"),(3.,"cota 3 veces holgada")):
        R={m:[] for m in ("fijo","adaptativo")}; tm={m:[] for m in R}; ts=[]
        for sem in range(20):
            g=np.random.default_rng(100+sem); x,y,d,B=datos(g,400); Bc=np.abs(d) if hol is None else B*hol
            A=usa(x,y) if estr=="umbral" else g.random((256,400))<.5
            C=A@d
            for m in (R if sem%2 else list(R)[::-1]):
                t=time.perf_counter(); r=cert(A,d,Bc,m,np.random.default_rng(sem)); tm[m].append(1e3*(time.perf_counter()-t)); assert C[r[3]]<=C.min()+1e-6; R[m].append(r[:3])
            t=time.perf_counter(); (suf_np(x,y,d) if estr=="umbral" else A@d); ts.append(1e3*(time.perf_counter()-t))
        print(f"{estr}, {nomb}: leer todo y sumar {np.median(ts):.3f} ms, 400 consultas")
        for m,v in R.items():
            q,a,o=np.mean(v,0); tt=np.median(tm[m]); print(f"   {m:10s} consultas {q:4.0f} ({100-q/4:4.1f} % menos)  actualiz. {a:7,.0f}  TODAS las operaciones {o:9,.0f}  {tt:5.1f} ms -> compensa si una consulta cuesta > {tt/(400-q)*1000:,.0f} us")
print("Perdida del elegido: en los 400 de entrenamiento y en problemas NUEVOS (poblacion de 200.000), en % del recorrido peor-mejor. 200 repeticiones, umbral")
gp=np.random.default_rng(9); X,Y,DD,_=datos(gp,200000); P=suf_np(X,Y,DD)/200000; rec=P.max()-P.min()
res={}
def mete(k,j,C): res.setdefault(k,[]).append(((C[j]-C.min())/(C.max()-C.min())*100,(P[j]-P.min())/rec*100,C[j]<=C.min()+1e-9))
for sem in range(200):
    g=np.random.default_rng(3000+sem); x,y,d,B=datos(g,400); C=suf_np(x,y,d); A=usa(x,y)
    i=g.permutation(400); tz=[]; q,_,_,w=cert(A,d,B,"adaptativo",traza=tz); mete("certificado completo",w,C); res.setdefault("q",[]).append(q)
    for n in (50,100,200):
        mete(f"azar n={n}",int(np.argmin(suf_np(x[i[:n]],y[i[:n]],d[i[:n]]))),C); mete(f"orden adaptativo parado en n={n}",tz[min(n,len(tz))-1],C)
        o=np.argsort(-B)[:n]; mete(f"los n de mayor cota, n={n}",int(np.argmin(suf_np(x[o],y[o],d[o]))),C)
    mete("leer los 400",int(np.argmin(C)),C)
print(f"   consultas medias del certificado: {np.mean(res.pop('q')):.0f}")
for k,v in sorted(res.items()): v=np.array(v,float); print(f"   {k:34s} exacto {100*v[:,2].mean():3.0f} %  perdida entrenamiento {v[:,0].mean():5.2f} %  perdida en nuevos {v[:,1].mean():5.2f} % ± {v[:,1].std()/200**.5:.2f}")
