"""Modo de evaluación. No controla dispositivos ni desactiva alarmas."""
class Auditor:
 def __init__(self,umbral,radio):
  if not (radio>=0 and radio<float('inf') and abs(umbral)<float('inf')):raise ValueError()
  self.t=umbral;self.r=radio;self.revisar=False
 def paso(self,c,d,leer):
  from math import isfinite
  if self.revisar or not all(isfinite(x) for x in (c,d)):
   self.revisar=True
  else:
   x=(c+d)/2
   if x+self.r<self.t:return False,'inferido'
   if x-self.r>=self.t:return True,'inferido'
  b=leer()
  if not isfinite(b):
   self.revisar=True
   return None,'sin dato'
  if not self.revisar and abs(b-x)>self.r:self.revisar=True
  return b>=self.t,'revision completa' if self.revisar else 'medido'
if __name__=='__main__':
 import numpy as np
 for f,t in [('nuevo',22),('suelo',25)]:
  a=np.load(f+'.npy').astype(int);b,c,d=a[:,1:].T;train=a[:,0]<=2020
  r=int(abs(2*b-c-d)[train].max())
  model=Auditor(t*100,r);n=err=positives=0
  for i in np.flatnonzero(~train):
   v,modo=model.paso(int(c[i]),int(d[i]),lambda:int(b[i]))
   n+=modo!='inferido';err+=v!=(b[i]>=t*100);positives+=v
  print(f,t,r/100,n,positives,err)
