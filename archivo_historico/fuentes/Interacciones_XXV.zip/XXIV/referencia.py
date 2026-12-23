import numpy as np,pandas as pd
a=np.load('electricidad.npz');x=a['x'];y=a['y']
ix=np.load('lotes.npz')['potencia_id'];cal=ix[:19].ravel();te=ix[19:].ravel()
rows=[]
for nm,ids in [('prueba',te),('todas',np.arange(len(y)))]:
 for how,t in [('nominal',800),('minimo_cal',int(x[cal][y[cal]==1].min())),('margen_exploratorio',795),('minimo_total_ex_post',int(min(x[y==1])))]:
  rows.append([nm,how,t,len(ids),sum(y[ids]),sum(x[ids]>=t),sum(y[ids][x[ids]<t])])
out=pd.DataFrame(rows,columns='base regla umbral registros p consultas omitidos'.split())
out.to_csv('referencia.csv',index=False)
print(out.to_string(index=False))
