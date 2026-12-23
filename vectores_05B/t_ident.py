import sys,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'lib')); import numpy as np, vq
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'cabeza/lib')); import codec
g=np.random.default_rng(1); x=vq.f4(g.normal(size=(4000,128))*np.exp(g.normal(size=(4000,1))))
for b in (2,3,4):
    y,o=codec.encode(x,b);y2,o2=vq.rejilla(x,b,2,1,vq.tabla_tcq(b,2),bytes_=True); d=(o!=o2).any(1); e=((x-y)**2).sum(1);e2=((x-y2)**2).sum(1)
    print(b,'grupos distintos',int(d.sum()),'de',len(d),'solo escala',int((d&(o[:,2:]==o2[:,2:]).all(1)).sum()),'ECM total rel',e2.sum()/e.sum()-1,'peor grupo',np.abs(e2/e-1).max(),'decod cruzada',abs(codec.decode(o2,b)-y2).max())
