"""Reprueba de la corrección del empate, con los mismos estados y datos."""
from ejecutar import *
a=np.vstack([np.zeros((1,512)),np.random.default_rng(42).standard_normal((100,512))]).astype('f')
data={}
for name in ['cascada','prioridad']:
    k=ct.CDLL(str(base/(name+'.so')))
    k.elegir.argtypes=[ct.c_int]+[P]*9
    results=[]
    for i,x in enumerate(a):
        y=k.elegir(n,ptr(u),ptr(x),*args)
        assert y==directa(x)
        if i==0:assert y==0 and tuple(st)==(0,0)
        results.append(st.copy())
    data[name]=dict(estados=len(a),errores=0,nulo=results[0].tolist(),total=np.sum(results,axis=0).tolist())
print(data);(base/'empate.json').write_text(json.dumps(data,indent=2)+'\n')
