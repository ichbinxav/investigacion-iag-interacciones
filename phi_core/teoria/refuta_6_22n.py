"""Refuta 22 dentro del nucleo: enchufe contra rivales fuertes en el MISMO juguete del autor. uso: c semilla_ini segundos"""
import sys, os, time, importlib.util, numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); s=importlib.util.spec_from_file_location('en22',os.path.join(AQ,'22_enchufe.py')); E=importlib.util.module_from_spec(s); s.loader.exec_module(E)
T=[l for x in E.carga('lenguajes','LENGUAJES') for l in x]; ent=[l for l in T if l.nombre.lower().startswith('enter')]; c=int(sys.argv[1]); t=time.time(); R=[]; k=int(sys.argv[2])
print('lenguajes',[l.nombre for l in T])
while time.time()-t<float(sys.argv[3]):
    f=[E.examina(E.U(k,c),cl(L,semilla=k,seg=.5),n=120)['acierto'] for cl,L in ((E.PhiCore,ent),(E.PhiSim,ent),(E.PhiCore,T),(E.PhiSim,T))]
    R.append(f); print(k,np.round(f,3),flush=True); k+=1
print('c',c,'solo enteros / +sim / todos / todos+sim',np.round(np.mean(R,0),3),'n',len(R))
