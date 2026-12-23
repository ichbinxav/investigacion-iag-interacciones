# Sigue aprendiendo una tabla de vectores_05B desde donde se paro. Datos nuevos en cada vuelta y medias con olvido (0,75).
# Uso: entrena.py RAIZ TMP b v segundos max_vueltas ; reanudable. Solo ruido gaussiano: no ve pesos ni textos.
import sys,time,pathlib,numpy as np
R,P,b,v,seg,mx=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6])
sys.path.insert(0,str(P/'lib'));import vq;vq.L.hilos(1)
k=f'b{b}_v{v}_r1';f=P/(k+'.npz');NG=8192
if f.exists():z=np.load(f);T,h,N,S=z['T'],list(z['h']),z['N'],z['S']
else:T,h=np.load(R/'vectores_05B/datos/tablas.npz')[k].astype('f4'),[];N=S=np.zeros(T.size)
t=time.time();d=0
while len(h)<mx and time.time()-t+d<seg:
    t1=time.time();x=vq.f4(np.random.default_rng([900+10*b+v,len(h)]).normal(size=(NG,128)))
    e,w,_=vq.fija(x,b,v,1,T,1,vent=True);N=.75*N+np.bincount(w,minlength=T.size);S=.75*S+np.bincount(w,x.ravel(),minlength=T.size)
    T=vq.f4(np.where(N>0,S/np.maximum(N,1e-9),T));h.append(e);np.savez(f,T=T,h=h,N=N,S=S);d=time.time()-t1
print(k,'vueltas',len(h),'s/vuelta',round(d,1),[round(q,6) for q in h[:2]+h[-4:]],flush=True)
sys.exit(0 if len(h)<mx else 3)
