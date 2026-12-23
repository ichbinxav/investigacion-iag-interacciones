"""Experimental API for exact integer measurements; no dataset or label input.
read(indices,kind,weights) supports kind 1 exact count, kind 2 weighted integer sum,
kind 4 signed weighted integer sum. Inputs include only available auxiliary data."""
import numpy as np
from engine import recover
from residual import Predictor,ResidualOracle,real_read
class ResidualController:
 def __init__(self):
  self.pred=Predictor();self.scores=np.zeros(5)
 def acquire(self,aux,read,verify=None):
  if len(aux)!=128:raise ValueError('128 positions required')
  order=np.argsort(aux,kind='stable').tolist();cand=self.pred.candidates(aux)
  j=int(np.argmin(self.scores));O=ResidualOracle(read,cand[j])
  result=recover(O,order,'moment6')^cand[j]
  if verify is not None:
   a=list(range(128));w=[-1 if result>>i&1 else 1 for i in a]
   if result.bit_count()+verify(a,4,w)!=0:raise ValueError('verification rejected; do not learn')
  for k,m in enumerate(cand):
   R=ResidualOracle(real_read(result),m);assert recover(R,order,'moment6')^m==result
   self.scores[k]=.95*self.scores[k]+R.calls
  self.pred.learn(aux,result)
  return result,{'calls':O.calls+int(verify is not None),'signed':O.signed+int(verify is not None),'predictor':j,'bits':O.bits+8*int(verify is not None)}
