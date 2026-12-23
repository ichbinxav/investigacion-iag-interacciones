# (a) las distancias con matmul coinciden con el calculo directo; (b) mal caso del perezoso en el plano
import numpy as np, warnings; warnings.filterwarnings('ignore')
src=open('prueba.py').read().split('def rehace_margen')[0]; exec(src)
F=flujo(EX,80,.3,300,11); D,C,G,v=prep(F)
print('finitas',np.isfinite(D).all() and np.isfinite(G).all(),'dif max',max(abs(np.linalg.norm(P-f,axis=1)-D[i]).max() for i,f in enumerate(F)))
for al in (.25,.1,.03,.01):
    m=int(np.pi/(2*np.arcsin(min(1,al/(2*(1-al))*1.000001)))); th=np.pi/2+np.arange(m)*np.pi/m
    pts=np.vstack([[.4,0],[0,0],(1-al)*np.c_[np.cos(th),np.sin(th)]]); f=1-np.linalg.norm(pts,axis=1); ev=[]
    for i,q in enumerate(pts):
        if not any(np.linalg.norm(q-pts[j])<f[j] for j in ev): ev.append(i)
    print('alfa',al,'puntos',len(pts),'perezoso',len(ev),'clarividente 1')
