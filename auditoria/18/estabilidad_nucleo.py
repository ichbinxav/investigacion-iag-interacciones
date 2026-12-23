"""Interacciones III: los 32 pixeles 'imprescindibles' (y el tamano minimo 41) se dedujeron de una sola muestra.
Remuestrea las 1.221 imagenes de entrenamiento y repite la busqueda exacta original (digits_cov.solve).
Uso: python estabilidad_nucleo.py COPIA_III CARPETA_IV [salida.json] [replicas]   (escribe certificados en COPIA_III/resultados)"""
import sys,json,time
from pathlib import Path
import numpy as np
sys.path.insert(0,sys.argv[1]);import digits_cov as D
q=Path(sys.argv[2]);X=np.load(q/'datos/digitos.npz')['X'].astype('i8');tr=np.load(q/'datos/indices_digitos.npz')['entrenar']
ref=json.loads((Path(sys.argv[1])/'resultados/digitos.json').read_text())['41'];C=set(ref['core'])
def minimo(M):
    for k in range(37,47):
        s=D.solve(M,k)
        if s['valid']:return k,s
k,s=minimo(D.matrix(X[tr]));assert k==41 and set(s['core'])==C and s['valid']==99
ex=np.array(ref['example'])-1
rng=np.random.default_rng(18);B=int(sys.argv[4]) if len(sys.argv)>4 else 20;rows=[];inn=np.zeros(65,int);t=time.time()
for b in range(B):
    M=D.matrix(X[rng.choice(tr,len(tr))]);k,s=minimo(M);c=set(s['core']);inn[list(c)]+=1
    rows.append(dict(k_min=k,soluciones=s['valid'],nucleo=len(c),de_los_32=len(c&C),ejemplo41_pasa=bool(20*int(M[np.ix_(ex,ex)].sum())>=19*int(M.sum()))))
    print(b,rows[-1],round(time.time()-t,1),flush=True)
r=dict(replicas=rows,obligatorios_en_todas=[i for i in sorted(C) if inn[i]==B],veces_de_cada_uno={i:int(inn[i]) for i in sorted(C)})
print('obligatorios originales que lo son en todas:',len(r['obligatorios_en_todas']),'de',len(C))
if len(sys.argv)>3:Path(sys.argv[3]).write_text(json.dumps(r,indent=1))
