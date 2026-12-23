# EXPLORATORIO, decidido después del examen: ¿cuándo compensa aceptar riesgo? Bloques sintéticos independientes, tabla homogénea.
import numpy as np, json
from prueba import muestreo, minimo
rng=np.random.default_rng(77); out=[]
for N in (256,4096,65536,1048576):
    for mg in (.03,.1,.3):
        for sg in (-1,1):
            x=[];mi=[];er=0;reps=20 if N<1e6 else 4
            for _ in range(reps):
                s=np.maximum(1,rng.normal(1e6,1e5,N)).astype(np.int64); f=np.clip(rng.normal(.3,.05,N),0.01,.99); c=(f*s).astype(np.int64)
                L=np.zeros(N,np.int64); U=s; e=.3*s; T=int(c.sum()*(1+sg*mg)); n,r=muestreo(L,U,c,e,T,rng); er+=r!=(c.sum()>T); x.append(n/N); mi.append(minimo(L,U,c,T)/N)
            out.append(dict(bloques=N,margen=mg,respuesta='SI' if sg<0 else 'NO',muestreo=float(np.mean(x)),minimo_exacto=float(np.mean(mi)),errores=int(er),rep=reps)); print(out[-1])
            json.dump(out,open('escala.json','w'),indent=1)
