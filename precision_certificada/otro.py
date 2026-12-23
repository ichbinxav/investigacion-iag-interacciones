# Comprobacion aparte: numpy en CPU, doble precision, codigo propio, 6 estados de otro sitio y 20.000 filas mas las 300 mejores
import os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/wl28_salida'); os.chdir(R+'/wl28_salida'); import archivo2 as A
M=A.Lector('mix_337.bin'); H=np.load('examen_estados.npy',mmap_mode='r'); U=np.load(os.environ['DIRS'])[:,:64].astype('f8'); U,_=np.linalg.qr(U)
ix=[777,20011,41234,60606,75075,86001]; h=np.array(H[ix]).astype('f8'); hr=h-(h@U)@U.T
g=np.random.default_rng(5); f=np.sort(g.choice(152064,12000,replace=False)); W=np.concatenate([M.filas(int(a),int(a)+1) for a in f]).astype('f8')
y=W@h.T; B=W.reshape(len(W),14,256); esc=abs(B).max(2); hb=np.linalg.norm(hr.reshape(6,14,256),axis=2); u=g.random(3584)-.5
for b in (3,4,6):
    p=2*esc/2**b; uu=u.reshape(14,256)[None]*p[:,:,None]; q=np.round((B+uu)/p[:,:,None])*p[:,:,None]-uu; E=q-B   # redondeo con sorteo, otro codigo
    ap=q.reshape(len(W),-1)@hr.T+(W@U)@(h@U).T; d=abs(ap-y); ra=np.linalg.norm(E,axis=2)@hb.T; rb=np.sqrt(np.log(2*152064*5/1e-3)/2)*np.sqrt((p**2)@(hb**2).T)
    print(b,'bits: error max',d.max().round(3),'| cota A media',ra.mean().round(2),'fallos',int((d>ra).sum()),'| cota B media',rb.mean().round(2),'fallos',int((d>rb).sum()),'| error tipico',d.std().round(3))
print('energia fuera de las 64 direcciones',(hr**2).sum()/(h**2).sum())
