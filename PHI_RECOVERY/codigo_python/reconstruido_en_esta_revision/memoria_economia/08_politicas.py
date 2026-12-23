"""PHI-85/94. Politicas de umbral (a,b) en rejilla 16x16=256: en el problema k se aplica la opcion especial si x>=a y y>=b.
Coste(politica)=base+sum_k usa_ik*d_k. Datos sinteticos MIOS; K=256, N=4000 y N=400 son del documento."""
import numpy as np, time, sys, warnings
warnings.filterwarnings("ignore")   # avisos espurios de matmul en macOS; los resultados se comprueban con allclose
from statistics import median
def datos(g,N,m=16):
    x=g.integers(0,m,N); y=g.integers(0,m,N); B=g.gamma(2,1,N)                  # cota conocida |d|<=B
    d=B*np.clip(-(x+y-(m-1))/(m-1)*.6+g.normal(0,.6,N),-1,1); return x,y,d,B     # beneficio crece con x+y
def usa(x,y,m=16):
    a,b=np.divmod(np.arange(m*m),m); return (x[None]>=a[:,None])&(y[None]>=b[:,None])
def exh_py(x,y,d,m=16):
    xl,yl,dl=x.tolist(),y.tolist(),d.tolist(); o=[]
    for a in range(m):
        for b in range(m):
            s=0.
            for i,j,v in zip(xl,yl,dl):
                if i>=a and j>=b: s+=v
            o.append(s)
    return np.array(o)
def exh_np(x,y,d,m=16): return usa(x,y,m)@d
def suf_py(x,y,d,m=16):
    S=[[0.]*(m+1) for _ in range(m+1)]
    for i,j,v in zip(x.tolist(),y.tolist(),d.tolist()): S[i][j]+=v
    for i in range(m-1,-1,-1):
        for j in range(m-1,-1,-1): S[i][j]+=S[i+1][j]+S[i][j+1]-S[i+1][j+1]
    return np.array([S[i][j] for i in range(m) for j in range(m)])
def suf_np(x,y,d,m=16):
    H=np.bincount(x*m+y,weights=d,minlength=m*m).reshape(m,m); return H[::-1,::-1].cumsum(0).cumsum(1)[::-1,::-1].ravel()
print("== 1. PHI-85/87: 256 criterios x 4000 tareas (documento: 265 ms exhaustivo, 397 ms PHI, 0,661 ms sumas acumuladas)")
x,y,d,B=datos(np.random.default_rng(0),4000); fs=[exh_py,exh_np,suf_py,suf_np]; ref=exh_np(x,y,d); T={f.__name__:[] for f in fs}
for r in range(9):
    for f in (fs if r%2 else fs[::-1]):
        t=time.perf_counter(); o=f(x,y,d); T[f.__name__].append(1e3*(time.perf_counter()-t)); assert np.allclose(o,ref)
N={"exh_py":"exhaustivo, bucle Python","exh_np":"exhaustivo, numpy","suf_py":"sumas acumuladas, bucle Python","suf_np":"sumas acumuladas, numpy"}
for k,v in T.items(): print(f"   {N[k]:32s} {median(v):8.3f} ms")
print(f"   mismo lenguaje: Python {median(T['exh_py'])/median(T['suf_py']):.0f} veces; numpy {median(T['exh_np'])/median(T['suf_np']):.0f} veces")

