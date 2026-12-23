"""Fit once. Inspect via a callable read(channel) returning one value.
Use the same preprocessing in development and deployment.
"""
import numpy as np
from scipy.linalg import solve
from detectar import rank_bounds
from limites import exact_min
from espectro import kmin,choose
class Motor:
 def __init__(self,train,cal):
  train=np.asarray(train,float);cal=np.asarray(cal,float)
  if train.ndim!=2 or cal.ndim!=2 or train.shape[1]!=cal.shape[1] or train.shape[1]<=8 or len(cal)<1:raise ValueError('Dimensiones de espectros')
  if not np.isfinite(train).all() or not np.isfinite(cal).all():raise ValueError('Valores ausentes')
  self.n=train.shape[1];self.a=np.linspace(0,self.n-1,8,dtype=int);self.pool=np.setdiff1d(np.arange(self.n),self.a)
  self.mu=train.mean(0);self.sd=train.std(0)
  if min(self.sd)<=0:raise ValueError('Canal constante')
  z=(train-self.mu)/self.sd;self.th=np.quantile(z,.9,axis=0)
  T=z[:,self.a];H=solve(T.T@T+.01*np.eye(len(self.a)),T.T)
  self.B=H@z
  R=(z-T@self.B)/(1-np.diag(T@H))[:,None];R[:,self.a]=0
  self.E=np.maximum(np.max(abs(R),axis=0),1e-10);self.E[self.a]=0
  L=np.maximum(np.max(abs(np.diff(R,axis=1)),axis=0),1e-10)
  scores=[];ks=[]
  for w in (cal-self.mu)/self.sd:
   hat,seq=self.predict(w[self.a])
   r=w-hat
   scores.append(max((abs(r[self.pool])/self.E[self.pool]).max(),(abs(np.diff(r))/L).max()))
   ks.append(kmin(((w>=self.th)!=(hat>=self.th))[seq]))
  self.k=max(ks);self.scale=max(scores)
  s=self.s=np.r_[0,np.cumsum(self.scale*L)]
  E=self.scale*self.E
  self.amp=np.maximum(0,np.minimum(np.minimum.accumulate(E-s)+s,np.minimum.accumulate((E+s)[::-1])[::-1]-s))
  self.amp[self.a]=0
 def predict(self,anchor):
  hat=anchor@self.B;hat[self.a]=anchor
  seq=self.pool[np.argsort(abs(hat[self.pool]-self.th[self.pool])/self.E[self.pool],kind='stable')]
  return hat,seq
 def inspect(self,read,*,exact=False):
  cache={}
  def query(j):
   j=int(j)
   if j not in cache:
    v=float(read(j))
    if not np.isfinite(v):raise ValueError('Lectura no finita')
    cache[j]=(v-self.mu[j])/self.sd[j]
   return cache[j]
  hat,seq=self.predict(np.array([query(j) for j in self.a]))
  t=self.th-hat;lo=-self.amp.copy();hi=self.amp.copy();alarm=None
  fallback=False
  while True:
   if alarm is None:
    low,high=rank_bounds(lo,hi,t,self.s,seq)
    if exact and low<=self.k<high:low=exact_min(lo,hi,t,self.s,seq)
    if low>self.k or high<=self.k:alarm=(len(cache),bool(low>self.k))
   ids=np.flatnonzero((lo<t)&(hi>=t))
   if not len(ids):pred=lo>=t;break
   j=choose('cercania',ids,lo,hi,self.s,t,None,self.k)
   value=query(j)-hat[j]
   if value<lo[j]-1e-10 or value>hi[j]+1e-10:
    pred=np.array([query(i) for i in range(self.n)])>=self.th
    fallback=True;alarm=None;break
   d=abs(self.s-self.s[j]);lo=np.maximum(lo,value-d);hi=np.minimum(hi,value+d)
   lo[j]=hi[j]=value
  est=kmin((pred!=(hat>=self.th))[seq])
  if alarm is None:alarm=(len(cache),bool(est>self.k))
  return dict(etiquetas=pred,canales=list(cache),k=self.k,k_estimado=est,alarma=bool(est>self.k),
              primera_decision=alarm[0],lectura_completa_por_contradiccion=fallback)
