import sys,pathlib,time; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'lib')); import numpy as np, vq
x=vq.f4(np.random.default_rng(3).normal(size=(8192,128)))
for b,v,r in ((2,2,1),(2,6,1),(3,6,1),(2,8,1),(2,8,2)):
    T=vq.tabla_tcq(b,v) if r==1 else vq.f4(np.random.default_rng(3).normal(size=1<<(v+b)))
    t=time.time();y=vq.rejilla(x,b,v,r,T,cola=1);print(b,v,r,round(time.time()-t,2),'s/1M pesos',((x-y)**2).mean())
