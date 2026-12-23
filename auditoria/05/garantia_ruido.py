"""Prueba dura de la garantia: delta grande para ver fallos; mitad de leyes nuevas; ruido supuesto correcto y equivocado."""
import types,pathlib,json,math
A=pathlib.Path(__file__).resolve().parent; m=types.ModuleType('mr'); m.__file__=str(A/'memoria_ruido.py'); exec((A/'memoria_ruido.py').read_text(),m.__dict__)
R=[]
for dl in (.2,.05):
    for e,e0 in ((.05,.05),(.1,.02),(.02,.1)):
        n=err=0
        for s in (11,12,13): T=m.tareas(s,.5,700); c=m.corregido(T,dl,e,e0,s,1); n+=len(T); err+=c[1]
        R.append(dict(delta=dl,ruido=e,supuesto=e0,tareas=n,errores=err,tasa=err/n)); print(R[-1],flush=True)
(A/'garantia_ruido.json').write_text(json.dumps(R,indent=0))
