"""Finite-sample certificate, conditioning on the exact stored loss numbers."""
import numpy as np,json
from fractions import Fraction as Q
from statistics12 import CODES,getcontrols
def limit():
 # Alternating series at 1/50. Even truncation is a lower bound.
 v=Q(1,50)
 lower=sum((-1)**(n+1)*v**n/n for n in range(1,19))
 return lower,lower+v**19/19
def windows(x):
 return [sum(map(Q.from_float,map(float,row)))/128 for row in x.reshape(8,128)]
def radius(d,b):
 """Minimum mass moved from a uniform distribution on eight windows to reach b."""
 avg=sum(d)/8
 if avg>=b:return Q(0)
 highest=max(d)
 if highest<b:return None
 cost=Q(0)
 for low in sorted(d):
  slope=highest-low
  if slope==0:break
  q=min(Q(1,8),(b-avg)/slope)
  cost+=q;avg+=q*slope
  if avg==b:return cost
 raise AssertionError('target not reached')
def safe_percentage(v):
 # Floor, not nearest, to give a valid lower decimal bound even after formatting.
 return (v*100*10000//1)/10000
def cert():
 x=np.load('scores12.npz');assert list(x['names'])==CODES
 lo,hi=limit();assert 0<hi-lo<Q(1,10**30)
 controls=['GPTQ','AWQ','GPTQ-E8','WL11']
 out=dict(log_low=str(lo),log_high=str(hi),models={k:{} for k in CODES})
 for k,s in enumerate(('main','extra')):
  sl=slice(1024*k,1024*(k+1))
  y=x['labels'][sl];a=getcontrols(s,y)[0]
  q=np.load('reference/sweep_'+s+'.npz');j=q['candidates'].tolist().index(15)
  assert np.array_equal(q['labels'].reshape(-1),y)
  ref=list(map(windows,np.vstack((a,q['loss'][j].reshape(-1)))))
  for i,key in enumerate(CODES):
   v=windows(x['loss'][i,sl])
   diff=[[p-z for p,z in zip(v,f)] for f in ref]
   worst=max(sum(d)/8 for d in diff)
   assert worst<lo
   radii=[radius(d,lo) for d in diff]
   finite=[(val,j) for j,val in enumerate(radii) if val is not None]
   t,j=min(finite) if finite else (Q(1),None)
   upper=radius(diff[j],hi) if j is not None else Q(1)
   assert t<=upper and upper-t<Q(1,10**27)
   out['models'][key][s]=dict(worst_exact=str(worst),lower_margin=float(lo-worst),radius_lower=str(t),radius_upper=str(upper),guaranteed_pct=safe_percentage(t),binding=controls[j] if j is not None else None)
 for i,item in out['models'].items():
  t=min(Q(w['radius_lower']) for w in item.values())
  item['guaranteed_pct']=safe_percentage(t)
  print(i,item['guaranteed_pct'],[(k,item[k]['binding'],item[k]['lower_margin']) for k in ('main','extra')])
 json.dump(out,open('certify12.json','w'),allow_nan=False,indent=2)
if __name__=='__main__':cert()
