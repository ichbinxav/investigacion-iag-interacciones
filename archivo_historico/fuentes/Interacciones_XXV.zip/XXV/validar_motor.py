import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[v]='1'
from calibrado import sets
from motor import Motor
import numpy as np,pandas as pd
out=[]
for name,e,f,tr,te,ids in sets():
 nc=19 if len(tr)>=50 else 9
 ix=np.random.default_rng(25+f).permutation(len(tr))
 m=Motor(tr[ix[nc:]],tr[ix[:nc]])
 for i,w in zip(ids,te):
  called=[]
  def read(j):
   assert j not in called
   called.append(j)
   return w[j]
  a=m.inspect(read)
  target=(w-m.mu)/m.sd>=m.th
  assert np.array_equal(target,a['etiquetas']) and called==a['canales']
  out.append([name,e,f,i,len(called),a['k'],a['k_estimado'],int(a['alarma']),a['primera_decision']])
z=pd.DataFrame(out,columns='base equipo pliegue muestra canales k k_estimado alarma primera'.split())
z.to_csv('validacion_motor.csv',index=False)
assert len(z)==358 and z.alarma.sum()==11 and z.canales.sum()==39975
print(z.groupby('base')[['canales','alarma']].sum())
