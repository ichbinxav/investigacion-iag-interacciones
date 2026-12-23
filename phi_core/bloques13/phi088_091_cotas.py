"""PHI-88/91: cotas residuales genericas frente a cotas diferenciales.
RECONSTRUCCION NUESTRA (dic-2026), NO es el programa original, que no existe.
Documento: 8.000 observaciones compartidas, 1.015.333 actualizaciones; las cotas genericas quitan poco.
Supuestos MIOS, fijados antes de ejecutar:
 S1 256 estrategias de umbral (a,b) en 16x16, como en PHI-85/87: la estrategia actua en la tarea k si x_k>=a, y_k>=b.
 S2 4.000 tareas con dos lecturas cada una (coste sin actuar y actuando) = 8.000 observaciones; sin poda, 256x4.000 = 1.024.000 actualizaciones.
 S3 generica: el total de i esta en parcial_i +- lo que queda sin leer (lo que i usaria); se elimina i si su minimo supera el maximo de otra.
 S4 diferencial: L_ij del documento, contra la mejor parcial. S5 orden de lectura al azar. S6 tres cotas B: ajustada, 3 veces holgada, constante.
Rival fuerte: leer todo y sumas acumuladas (N + 2 m^2 sumas), exacto."""
import numpy as np, time
m=16
def datos(g,N):
    x,y=g.integers(0,m,(2,N)); B=g.gamma(2,1,N); d=B*np.clip(-(x+y-15)/15*.6+g.normal(0,.6,N),-1,1); return x,y,d,B
def usa(x,y): a,b=np.divmod(np.arange(m*m),m); return (x[None]>=a[:,None])&(y[None]>=b[:,None])
def poda(A,d,B,modo,cada=1):
    viva=np.arange(len(A)); par=np.zeros(len(A)); act=0; n=A.shape[1]; hg=A@B; j=0; hd=(A!=A[0])@B; q95=None
    for k in range(n):
        c=A[viva,k]; par[viva[c]]+=d[k]; act+=len(viva)
        if modo=="gen": hg[viva[c]]-=B[k]; fuera=par[viva]-hg[viva]>(par[viva]+hg[viva]).min()+1e-6      # 1e-6: hay redondeo al restar miles de B
        else:
            hd[viva[c!=A[j,k]]]-=B[k]; nj=viva[np.argmin(par[viva])]
            if nj!=j: j=nj; hd[viva]=(A[viva,k+1:]!=A[j,k+1:])@B[k+1:]
            fuera=par[viva]-par[j]-hd[viva]>1e-6
        viva=viva[~fuera]
        if len(viva)==1: break
        if modo=="dif" and hd[viva].max()<=1e-9: break      # solo quedan empates
    return k+1,act,viva
if __name__=="__main__":
    N=4000; tot=256*N; print(f"sin poda {tot:,}; documento 1.015.333 = -{100*(1-1015333/tot):.2f} %")
    for nb in ("ajustada","3 veces holgada","constante = maximo"):
        R={"gen":[],"dif":[]}; ts=[]
        for s in range(6):
            g=np.random.default_rng(880+s); x,y,d,B=datos(g,N); A=usa(x,y); Bc={"a":B,"3":3*B,"c":np.full(N,B.max())}[nb[0]]; C=A@d
            t=time.perf_counter(); S=np.bincount(x*m+y,d,m*m).reshape(m,m)[::-1,::-1].cumsum(0).cumsum(1)[::-1,::-1].ravel(); ts.append(1e6*(time.perf_counter()-t)); assert np.allclose(S,C)
            for k in R: q,a,v=poda(A,d,Bc,k); assert C.argmin() in v; R[k].append((q,a,len(v)))
        for k,v in R.items(): v=np.array(v); print(f"cota {nb:19s} {k}: tareas leidas {v[:,0].mean():6.0f}  actualizaciones {v[:,1].mean():10,.0f} (-{100*(1-v[:,1].mean()/tot):.2f} %, min {v[:,1].min():,} max {v[:,1].max():,})",flush=True)
        print(f"    rival: sumas acumuladas {N+2*m*m:,} sumas, {np.median(ts):.0f} us, exacto")
    viol=0; g=np.random.default_rng(1)                       # teorema: la diferencial nunca es peor que la generica
    for _ in range(20000):
        a,b=g.random((2,12))<.5; B=g.gamma(2,1,12); d=B*g.uniform(-1,1,12); v=g.random(12)<.5
        dif=((a*1.-b)*d*v).sum()-((a!=b)*B*~v).sum(); gen=((a*1.-b)*d*v).sum()-((a*1.+b)*B*~v).sum(); viol+=dif<gen-1e-9
    print("teorema L_diferencial >= L_generica: violaciones en 20.000 casos:",viol)
