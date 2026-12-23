"""Alarma para excepciones raras. Uso: raras.py CARPETA_COPIA generador desde hasta salida
Explora como el rival (reparto parejo, 300 unidades, episodios de 12) y guarda, por accion y variable, n y aciertos de las mejores leyes y la sospecha original."""
import sys,json,time,os; Q=sys.argv[1]; sys.path[:0]=[Q+'/'+d for d in ('examen','practica','piezas','comun')]
import numpy as np
from base import *
import mundo
gen,d,h,sal=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
if gen=='cat': G=mundo.vida
else:
    import excepciones; G=excepciones.vida
from correr import entorno
hechas={json.loads(l)['v'] for l in open(sal)} if os.path.exists(sal) else set(); t0=time.time()
for v in range(d,h):
    if v in hechas: continue
    if time.time()-t0>28: break
    W=[]
    for k,it in enumerate(G(v)):
        r=np.random.default_rng([4242,v,k]); env,e=entorno(it['mundo'],np.random.default_rng([4243,v,k]),300); D=Datos(); s=None
        while env.quedan()>0:
            if s is None or D.t>=12: s=env.reset(); D.corta(); continue
            c=np.bincount([x[3] for x in D.f],minlength=A); a=int(r.choice(np.flatnonzero(c==c.min()))); s2=env.step(a); D.mete(s,a,s2); s=s2
        C={(a,i):Catalogo(F,i) for a in range(A) for F in [D.de(a)] for i in tocadas(F)}; S0,_=sospecha(C)
        W.append(dict(tipo=it['tipo'],aj=it['acciones_ajenas'],eps=it['mundo'].eps,o=[[int(a),int(i),C[a,i].n,[int(x) for x in np.sort(C[a,i].k)[::-1][:6]],float(S0[a,i])] for a,i in C]))
    open(sal,'a').write(json.dumps(dict(v=v,W=W))+'\n')
print(gen,sum(1 for _ in open(sal)),'vidas')
