"""One fixed binary cascade. Fit outside this class before using calibration data."""
from math import isfinite,inf,ceil
from fractions import Fraction
class Guard:
 def __init__(self,alpha='0.001'):
  self.alpha=Fraction(str(alpha))
  if not 0<self.alpha<1:raise ValueError('invalid risk')
  self.cut=inf
 def calibrate(self,records):
  scores=[]
  for margin,long,label in records:
   if not isfinite(margin) or label not in (0,1) or long not in (0,1):raise ValueError('invalid calibration')
   scores.append(abs(margin) if long==label and (margin>0)!=label else 0.)
  n=len(scores);k=ceil((n+1)*(1-self.alpha))
  self.cut=sorted(scores)[k-1] if k<=n else inf
  return self.cut
 def predict(self,margin,baseline):
  if not isfinite(margin) or abs(margin)<=self.cut:return baseline(),True
  return int(margin>0),False
