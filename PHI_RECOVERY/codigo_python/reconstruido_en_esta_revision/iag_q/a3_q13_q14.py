"""Q13: arbol de preguntas voraz frente al arbol OPTIMO exacto (programacion dinamica sobre los 3^16 subcubos).
Q14: fraccion real de puntos en que falla la hipotesis elegida y prueba de la regla «hacen falta unas 3/p comprobaciones»."""
import numpy as np, json, pathlib, math
from itertools import product
from math import comb
from numba import njit
from time import perf_counter as reloj
AQUI=pathlib.Path(__file__).resolve().parent
O=pathlib.Path('/private/tmp/claude-501/s/366774785156/scratchpad/phi_zip/PHI_RESEARCH/originals')
g={}; exec((O/'iag_q13.py').read_text().split("rng=np.random")[0],g); H=g['H']; B=g['B']; N=len(H)   # misma gramatica
def optimo(tablas,n):
    """devuelve (media optima, peor caso optimo) por DP exacta"""
    dentro=np.zeros(1<<n,dtype=np.uint8); dentro[tablas]=1; return dp(dentro,n)
@njit
def dp(dentro,n):
    T=3**n; pot=np.array([3**i for i in range(n)]); c=np.zeros(T,np.uint16); S=np.zeros(T,np.uint16); D=np.zeros(T,np.uint8)
    dig=np.zeros(n,np.int64)
    for k in range(T):
        t=k; libre=-1; v=0
        for i in range(n):
            d=t%3; t//=3; dig[i]=d
            if d==2: libre=i
            elif d==1: v|=1<<i
        if libre<0: c[k]=dentro[v]; continue
        c[k]=c[k-pot[libre]]+c[k-2*pot[libre]]
        if c[k]<=1: continue
        bs=1<<30; bd=1<<30
        for i in range(n):
            if dig[i]==2:
                a=k-pot[i]; b=k-2*pot[i]
                s=int(S[a])+int(S[b]); m=max(int(D[a]),int(D[b]))
                if s<bs: bs=s
                if m<bd: bd=m
        S[k]=bs+c[k]; D[k]=bd+1
    return S[T-1]/c[T-1],int(D[T-1]),int(c[T-1])
@njit
def voraz(B,vals,m,ids0):
    """arbol voraz de Q13 para cada objetivo: devuelve (hipotesis final, mascara de preguntas, numero)"""
    out=np.zeros((len(vals),3),np.int64)
    for q in range(len(vals)):
        ids=ids0.copy(); usado=0; k=0
        while len(ids)>1:
            mj=-1; mv=-1
            for j in range(m):
                if usado>>j&1: continue
                c=0
                for i in ids: c+=B[i,j]
                s=c*(len(ids)-c)
                if s>mv: mv=s; mj=j
            usado|=1<<mj; k+=1; y=(vals[q]>>mj)&1
            ids=np.array([i for i in ids if B[i,mj]==y])
        out[q,0]=ids[0]; out[q,1]=usado; out[q,2]=k
    return out
if __name__=='__main__':
    Hi=H.astype(np.int64); B8=B.astype(np.int64); todos=np.arange(N)
    r=voraz(B8,Hi,16,todos); t=reloj(); om,od,nn=optimo(Hi,16); seg=reloj()-t
    k=int(math.log2(N)); cota=(2*(N-2**k)*(k+1)+(N-2*(N-2**k))*k)/N
    # orden fijo: el natural del documento, y uno elegido vorazmente (mas parejas separadas)
    def fijo(orden):
        gr=np.zeros(N,int); vivo=np.ones(N,bool); tot=np.zeros(N)
        for j in orden:
            _,inv,cn=np.unique(gr,return_inverse=True,return_counts=True); act=cn[inv]>1
            tot+=act; gr=inv*2+B8[:,j]
        return tot.mean(),int(tot.max())
    def voraz_fijo():
        orden=[]; gr=np.zeros(N,int)
        for _ in range(16):
            mj=min((sum(np.unique(gr*2+B8[:,j],return_counts=True)[1]**2),j) for j in range(16) if j not in orden)[1]
            orden.append(mj); gr=np.unique(gr*2+B8[:,mj],return_inverse=True)[1]
        return orden
    of=voraz_fijo()
    q13=dict(hipotesis=N,voraz=(float(r[:,2].mean()),int(r[:,2].max())),optimo=(om,od),cota_informacion=(cota,math.ceil(math.log2(N))),fijo_natural=fijo(range(16)),fijo_mejorado=fijo(of),orden=of,seg_dp=seg,tabla_completa=16)
    print('Q13',q13)
    # ---- Q14 en TODAS las funciones fuera de la gramatica
    dentro=set(Hi.tolist()); F=np.array([v for v in range(65536) if v not in dentro],dtype=np.int64)
    t=reloj(); r=voraz(B8,F,16,todos); quedan=16-r[:,2]; dif=F^Hi[r[:,0]]
    assert not (dif&r[:,1]).any()                      # en lo ya preguntado coincide siempre
    e=np.array([int(x).bit_count() for x in dif])      # puntos que fallan entre los NO preguntados
    p=e/quedan
    tab=[]
    for b in (1,2,3,4,5,6,8,16):
        d=np.array([1-comb(int(q-x),min(b,int(q)))/comb(int(q),min(b,int(q))) for x,q in zip(e,quedan)])
        tab.append(dict(comprobaciones=b,detecta=float(d.mean()),detecta_si_falla_en_1=float(d[e==1].mean())))
    q14=dict(fuera_de_gramatica=len(F),quedan_medio=float(quedan.mean()),p_media=float(p.mean()),histograma_errores={int(x):int((e==x).sum()) for x in np.unique(e)},
        fraccion_total_media=float((e/16).mean()),deteccion=tab)
    print('Q14',json.dumps(q14,indent=0),reloj()-t)
    # regla 3/p: con ceil(3/p) lecturas (con reposicion / sin reposicion) detecta >=95 %?
    regla=[]
    for x in range(1,int(e.max())+1):
        s=e==x
        if not s.any(): continue
        qs=quedan[s]; ne=[]; rep=[]
        for q in qs:
            m=math.ceil(3*q/x); rep.append(1-(1-x/q)**m)
            k=next(b for b in range(1,int(q)+1) if 1-comb(int(q)-x,b)/comb(int(q),b)>=.95) ; ne.append(k)
        regla.append(dict(fallos=x,funciones=int(s.sum()),p=float((x/qs).mean()),tres_partido_p=float(np.mean(3*qs/x)),detecta_con_reposicion=float(np.mean(rep)),necesarias_sin_repetir=float(np.mean(ne)),puntos_que_quedan=float(qs.mean())))
        print(regla[-1])
    # coste que Q14 no cuenta: tareas BUENAS (dentro de la gramatica) y tabla completa tras detectar el fallo
    qi=q13['voraz'][0]; coste=[dict(comprobaciones=b,dentro=float(np.minimum(voraz(B8,Hi,16,todos)[:,2]+b,16).mean()),
        fuera_detectada='16 (hay que leer la tabla entera)') for b in (1,2,4,8)]
    print(coste)
    (AQUI/'salidas/a3_q13_q14.json').write_text(json.dumps(dict(q13=q13,q14=q14,regla=regla,coste=coste),indent=1))
