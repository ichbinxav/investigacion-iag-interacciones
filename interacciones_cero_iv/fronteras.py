"""Entradas sintéticas que fuerzan una decisión entre dos logits casi iguales."""
from ejecutar import *
pr=ct.CDLL(str(base/'prioridad.so'));pr.elegir.argtypes=[ct.c_int]+[P]*9
S=np.load('70teacher.npy')[:128]
R=S@W.T
counts=dict(pruebas=0,cambios_fp32=0,errores_cascada=0,errores_prioridad=0)
# Proyectar el estado sobre el hiperplano de empate entre sus dos mejores filas.
for x,r in zip(S,R):
    i,j=np.argpartition(r,-2)[-2:]
    d=W[i].astype('d')-W[j]
    if not d.any():continue
    tie=x-(x@d)/(d@d)*d
    k=int(abs(d).argmax())
    t=tie.astype('f')
    for target in [0,-np.inf,np.inf]:
        v=t.copy()
        if target:v[k]=np.nextafter(v[k],np.float32(target))
        ref=directa(v)
        counts['pruebas']+=1
        counts['cambios_fp32']+=int(ref!=blas(v))
        counts['errores_cascada']+=int(ref!=cuatro(v))
        counts['errores_prioridad']+=int(ref!=pr.elegir(n,ptr(u),ptr(v),*args))
print(counts)
(base/'fronteras.json').write_text(json.dumps(counts,indent=2)+'\n')
assert counts['errores_cascada']==counts['errores_prioridad']==0
