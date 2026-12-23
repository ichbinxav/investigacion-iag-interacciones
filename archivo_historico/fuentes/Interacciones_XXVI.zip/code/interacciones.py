"""Public interface. Train and calibrate separately, then provide a function read(i)."""
from cascada import Cascada,select,np
class Interacciones:
 def __init__(self,ajuste,calibracion,percentil=.90,inicio=2):
  A=np.asarray(ajuste,float);C=np.asarray(calibracion,float)
  if A.ndim!=2 or C.ndim!=2 or len(A)<3 or len(C)<1 or A.shape[1]!=C.shape[1] or A.shape[1]<3:raise ValueError('Se necesitan matrices de igual anchura con al menos tres columnas.')
  if not np.isfinite(A).all() or not np.isfinite(C).all():raise ValueError('Datos no finitos')
  self.mu=A.mean(0);self.sd=A.std(0);self.sd[self.sd<1e-12]=1
  Z=(A-self.mu)/self.sd
  (_,clase,diseno,a),_=select(Z)
  self.estructura=(clase,diseno,a)
  self.modelo=Cascada(Z,(C-self.mu)/self.sd,a,clase,inicio)
  self.modelo.th=np.quantile(Z,percentil,axis=0)
 def medir(self,lector):
  indices=[]
  def read(j):
   indices.append(int(j))
   valor=float(lector(int(j)))
   if not np.isfinite(valor):raise ValueError('Se necesita una lectura finita.')
   return (valor-self.mu[j])/self.sd[j]
  decision,n,segunda,completa=self.modelo.inspect(read)
  assert len(indices)==n==len(set(indices))
  return dict(decision=decision,indices=indices,segunda=segunda,contradiccion=completa)
