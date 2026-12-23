"""Refuta 24 contra el nucleo con TODOS sus lenguajes (el autor solo uso automatas). uso: ini segundos ruido"""
import sys, os, time, importlib.util, numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(AQ)); import nucleo
s=importlib.util.spec_from_file_location('en24',os.path.join(AQ,'24_enchufe.py')); E=importlib.util.module_from_spec(s); s.loader.exec_module(E)
class Con(nucleo.PhiCore):
    def _prueba(s): return E.prueba_huecos(s,super()._prueba)
T=[l for x in nucleo.carga('lenguajes','LENGUAJES') for l in x]; k=int(sys.argv[1]); t=time.time(); R=[]; ru=float(sys.argv[3])
while time.time()-t<float(sys.argv[2]):
    f=[nucleo.examina(E.Mundo(2,k,ru),c(L,semilla=k,seg=.2),n=40,semilla=k)['acierto'] for c,L in ((nucleo.PhiCore,T),(nucleo.PhiCore,T+[E.Zigzag()]),(Con,T+[E.Zigzag()]))]
    R.append(f); print(k,np.round(f,3),flush=True); k+=1
R=np.array(R); d=R-R[:,:1]; print('ruido',ru,'todos / +zigzag / +huecos',R.mean(0).round(3),'dif',d.mean(0).round(3),'+-',(d.std(0,ddof=1)/len(R)**.5).round(3),'n',len(R))
