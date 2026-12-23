# Redundancia de los bits de rejilla (libro de codigos de EXL3) con fuente gaussiana: ajuste en una mitad, juicio en la otra.
import ctypes as C,numpy as np,time,json
L=C.CDLL('./trellis.so');L.estados.argtypes=[C.c_void_p,C.c_void_p,C.c_long,C.c_int];L.tabla.argtypes=[C.c_void_p];L.prepara()
D=np.empty(65536,'f');L.tabla(D.ctypes.data);print('desv. del libro',D.std(),'max',abs(D).max(),'valores distintos',len(np.unique(D)),flush=True)
rng=np.random.default_rng(7);R={}
for K in (4,3):
    ops=[];t0=time.time();best=None
    for esc in (1.0,1.1,1.2,1.3,1.4):   # escala elegida con 6 teselas aparte
        x=(rng.standard_normal((6,256))*esc).astype('f');y=np.empty(x.shape,np.uint16);L.estados(x.ctypes.data,y.ctypes.data,6,K);d=np.square(D[y]-x).mean()/np.square(x).mean();best=min(best or (9,0),(d,esc))
    n=0;X=[];Y=[]
    while time.time()-t0<22 and n<1200:
        x=(rng.standard_normal((40,256))*best[1]).astype('f');y=np.empty(x.shape,np.uint16);L.estados(x.ctypes.data,y.ctypes.data,40,K);X.append(x);Y.append(y);n+=40
    x=np.concatenate(X);y=np.concatenate(Y);d=float(np.square(D[y]-x).mean()/np.square(x).mean());w=y.astype(np.int64)
    ok=((w[:,1:]>>K)==(w[:,:-1]&((1<<(16-K))-1))).mean()
    B=np.minimum((abs(D)*8).astype(int),31)
    alt=((w>>K)<<K)[...,None]+np.arange(1<<K);BA=B[alt];BW=B[w];h=n//2
    def coste(g,a,b): return np.log2(g[BA[a:b]].sum(-1))-np.log2(g[BW[a:b]])
    g=np.ones(32);c=np.bincount(BW[:h].ravel(),minlength=32)+.5
    for _ in range(60):
        s=1/g[BA[:h]].sum(-1);den=np.bincount(BA[:h].ravel(),weights=np.repeat(s.ravel(),1<<K),minlength=32)+1e-9;g=c/(den+.5);g/=g.max()
    v=coste(g,h,n);m=v.mean(1)
    r=dict(K=K,escala=best[1],teselas=n,err_rel=d,RD_gauss=-.5*np.log2(d),bits_reservados=float(v.mean()),ee=float(m.std()/len(m)**.5),consistente=float(ok),s=time.time()-t0);R[K]=r;print(r,flush=True);json.dump(R,open('e_trellis.json','w'),indent=1)
# Comprobacion de la prediccion para GPTQ: grupo gaussiano de 128, escala = max/7.5
z=rng.standard_normal((20000,128));s=abs(z).max(1,keepdims=True)/7.5;q=np.clip(np.round(z/s),-8,7).astype(int)+8;p=np.bincount(q.ravel(),minlength=16)/q.size;print('H0 gaussiano min-max grupo 128',-(p*np.log2(p)).sum())
