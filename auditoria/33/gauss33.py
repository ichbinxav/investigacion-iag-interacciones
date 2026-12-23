# Tablas nuevas frente a originales con ruido gaussiano NUNCA usado, en el contenedor real, y lectura desde los bytes. gauss33.py RAIZ TMP b v
import sys,pathlib,numpy as np
R,P,b,v=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);sys.path.insert(0,str(P/'lib'));import vq;vq.L.hilos(1)
k=f'b{b}_v{v}_r1';x=vq.f4(np.random.default_rng(777001).normal(size=(8192,128)));T0=np.load(R/'vectores_05B/datos/tablas.npz')[k].astype('f4');T1=np.load(P/(k+'.npz'))['T'].astype('f2').astype('f4')
E=[]
for n,T in (('original',T0),('nueva FP16',T1)):
    y,o=vq.rejilla(x,b,v,1,T,cola=1,bytes_=True);e=((y-x)**2).mean(1)/(x**2).mean();E.append(e);d=np.abs(vq.decodifica(o[:1024],b,v,1,T,cola=1)-y[:1024]).max();print(k,n,'ECM %.6f'%e.mean(),'bytes/grupo',o.shape[1],'lectura dif max %.1e'%d,flush=True)
d=E[1]-E[0];print('  cambio %.2f %% +- %.2f (EE)'%(100*d.mean()/E[0].mean(),100*d.std()/len(d)**.5/E[0].mean()))
