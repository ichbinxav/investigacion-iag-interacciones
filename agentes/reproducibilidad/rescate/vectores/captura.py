import sys,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'lib')); import flujo; from comun import *; import torch
L=lambda *a:print(*a,flush=True); old=dict(np.load(V/'datos/diag.npz'))
quiero=[n for n in FASE1 if 'down_proj' not in n]; H,D,X=flujo.pasa(quiero,log=L)
new={f'{n}|{f}':d for (n,f),d in D.items()}; print('contraste con la captura anterior (modelo entero): dif. rel. max.',max(float(np.abs(new[k]-old[k]).max()/old[k].max()) for k in new))
np.savez(V/'datos/diag.npz',**new)
for (n,f),h in H.items():
    d=np.sqrt(np.maximum(np.diag(h),1e-20)); np.savez(V/f'datos/H_{corta(n)}_{f}.npz',c=(h/d[:,None]/d[None]).astype('f2'),d=d.astype('f4'))
print('fin')
