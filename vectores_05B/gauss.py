# Fuente gaussiana: comprueba identidad con el codec, aprende tablas universales y mide ECM/varianza.
import sys,time,json,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'lib')); import numpy as np, vq
V=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(V.parent/'cabeza/lib')); import codec
g=np.random.default_rng(1); x=vq.f4(g.normal(size=(4000,128))*np.exp(g.normal(size=(4000,1))))
for b in (2,3,4):
    y,o=codec.encode(x,b); T=vq.tabla_tcq(b,2); y2,o2=vq.rejilla(x,b,2,1,T,bytes_=True); print('identidad con el codec b',b,'bytes iguales',(o==o2).all(),'max dif',abs(y-y2).max(),'decod',abs(vq.decodifica(o2,b,2,1,T)-y2).max(),flush=True)
    y3,o3=vq.rejilla(x,b,4,1,vq.tabla_tcq(b,4),cola=1,bytes_=True); print('  circular v=4 decod',abs(vq.decodifica(o3,b,4,1,vq.tabla_tcq(b,4),cola=1)-y3).max())
ent=vq.f4(np.random.default_rng(2).normal(size=(8192,128))); ex=vq.f4(np.random.default_rng(3).normal(size=(8192,128)))
res=[];tab={}
def anota(nom,b,e,**k): res.append(dict(metodo=nom,b=b,ecm=float(e),**k)); print(f'b={b} {nom:34s} ECM {e:.5f}  dB {-10*np.log10(e):.2f} limite {4.**-b:.5f}',k,flush=True)
grupo=lambda y:((y-ex)**2).mean()/(ex**2).mean()
for b in (2,3):
    anota('codec actual (4 est.)',b,grupo(vq.rejilla(ex,b,2,1,vq.tabla_tcq(b,2))))
    cfg=[(v,1) for v in (2,3,4,6,8)]+([(4,2),(6,2),(8,2)] if b==2 else [(6,3)])
    for v,r in cfg:
        t=time.time()
        if r==1: T0=vq.tabla_tcq(b,v); anota(f'TCQ Ungerboeck {1<<v} est. tabla fija',b,grupo(vq.rejilla(ex,b,v,1,T0,cola=1)))
        else: q=vq.ndtri((np.arange(1<<(v+b))+.5)/(1<<(v+b))); T0=vq.f4(np.random.default_rng(5).permutation(q))
        n=4096
        T,h=vq.aprende(b,v,r,T0*(1 if r==1 else 1.),ent[:n],it=30 if v+b<=9 else 15); tab[f'b{b}_v{v}_r{r}']=T; t2=time.time()
        e=grupo(vq.rejilla(ex,b,v,r,T,cola=1)); anota(f'rejilla r={r} {1<<v} est. aprendida',b,e,ecm_ini=h[0],ecm_ent=h[-1],iter=len(h),s_cod=round(time.time()-t2,2),s_aprende=round(t2-t,1))
    np.savez(V/'datos/tablas.npz',**tab)
for b,et in ((2,1),(3,2),(4,3)):
    m=(9,)
    for un in np.arange(.75,1.3,.05)*(1. if b==2 else 1.05):   # unidad: escala de red = un*sigma/algo
        for rel in ((1,) if b==2 else (.4,.45,.5,.55,.6,.7) if b==3 else (.2,.25,.3,.35)):
            s=un*.9; e=((vq.e8_plano(ex[:1000],et,rel,s)-ex[:1000])**2).mean()
            if e<m[0]: m=(e,s,rel)
    e,s,rel=m; anota('E8P escala fija',b,((vq.e8_plano(ex,et,rel,s)-ex)**2).mean(),sc=s,rel=rel); anota('E8P en grupo de 128 + FP16',b,grupo(vq.e8_grupo(ex,et,rel,s)))
json.dump(res,open(V/'out/gauss.json','w'),indent=1)
