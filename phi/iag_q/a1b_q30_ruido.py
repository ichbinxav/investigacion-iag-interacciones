"""Q30 en el terreno donde Gauss a secas NO sirve: k ecuaciones estropeadas (sistema incompatible).
Exito = dejar sin cumplir como mucho k ecuaciones. Rivales: Gauss a secas; Gauss sobre subconjuntos al azar
(decodificacion por conjuntos de informacion, Prange 1962) con el mismo tiempo que gasta la regla; reinicios de la regla."""
import numpy as np, json, pathlib, types
from time import perf_counter as reloj
AQUI=pathlib.Path(__file__).resolve().parent
m=types.ModuleType('q30'); m.__file__=str(AQUI/'a1_q30.py')
exec((AQUI/'a1_q30.py').read_text().split("f=AQUI/'salidas")[0],m.__dict__)
w=np.array(json.loads((AQUI/'salidas/a1_q30.json').read_text())['30']['pesos'])
def prange(A,b,k,limite,rr):
    t0=reloj(); mejor=49; n=0; orden=np.arange(48)
    while reloj()-t0<limite:
        n+=1; rr.shuffle(orden); # toma ecuaciones al azar hasta rango 24 (gauss para al llegar a 24 pivotes)
        x=parcial(A[orden],b[orden]); s=int(((A@x-b)%2).sum()); mejor=min(mejor,s)
        if mejor<=k: break
    return mejor,n,reloj()-t0
def parcial(A,b):
    pot=1<<np.arange(24,dtype=np.int64); F=((A.astype(np.int64)@pot)|(b.astype(np.int64)<<24)).tolist(); piv={}
    for f in F:
        for p,g in piv.items():
            if f>>p&1: f^=g
        v=f&0xFFFFFF
        if not v: continue
        p=(v&-v).bit_length()-1
        for q in piv:
            if piv[q]>>p&1: piv[q]^=f
        piv[p]=f
        if len(piv)==24: break
    x=np.zeros(24,dtype=np.int64)
    for p,g in piv.items(): x[p]=g>>24&1
    return x
R=[]
for k in (0,1,3,5):
    rng=np.random.default_rng(30); m.instances(rng,20); test=m.instances(rng,100); rr=np.random.default_rng(77+k)
    ex=dict(regla=0,gauss=0,prange=0); tr=tp=0.; intentos=[]
    for A,b,s in test:
        b=b.copy(); b[rr.choice(48,k,replace=False)]^=1
        t=reloj(); r=m.uno(A,b,s,w)[1]; dt=reloj()-t; tr+=dt; ex['regla']+=r<=k
        ex['gauss']+=m.gauss(A,b) is not None
        a,n,d=prange(A,b,k,dt,rr); ex['prange']+=a<=k; tp+=d; intentos.append(n)
    R.append(dict(estropeadas=k,**ex,ms_regla=tr*10,ms_prange=tp*10,intentos_prange=float(np.mean(intentos)))); print(R[-1])
(AQUI/'salidas/a1b_q30_ruido.json').write_text(json.dumps(R,indent=1))
