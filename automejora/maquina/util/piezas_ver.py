"cuanto se parece cada pieza guardada a la biblioteca verdadera (con disfraces permitidos). Uso: piezas_ver.py archivo.pkl vida n_mundos"
import sys, os, pickle; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import numpy as np, mundos_practica as W, motor as N
m,_=pickle.load(open(sys.argv[1],'rb')); L=W.vida(int(sys.argv[2]),0)[1]; ref=N.Maquina('inventora',0)
print('mundos vividos',m.nmun,'familias',{k:round(v,1) for k,v in m.rec.items() if v>.5})
for p in sorted(m.lib,key=lambda p:-p.usos)[:int(sys.argv[4]) if len(sys.argv)>4 else 14]:
    b=(0,-1,None)
    for k,t in enumerate(L):
        if t.ndim!=p.n: continue
        z=N.Pieza(np.where(np.arange(5)==t[...,None],0.,-3.)); g,e=ref._alinea(z.L,p.L); q=ref._viste(p.L,e); s=q.max(-1)-np.sort(q,-1)[...,-2]>1; b=max(b,((q.argmax(-1)==t)[s].mean() if s.any() else 0,k,'disfraz' if e[2] else ''),key=lambda x:x[0])
    print(f"n{p.n} usos {p.usos:5.1f} sabe {p.sabe():.2f} parecido {b[0]:.2f} con op {b[1]} {b[2]}")
