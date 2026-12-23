"""Numerical cross-check of the rational thresholds by linear programming."""
from statistics12 import *
from scipy.optimize import linprog
from fractions import Fraction
def run():
 x=np.load('scores12.npz');j=json.load(open('certify12.json'))
 I=np.eye(8);u=np.full(8,1/8)
 obj=np.r_[np.zeros(8),np.full(8,.5)]
 for k,name in enumerate(('main','extra')):
  sl=slice(1024*k,1024*(k+1));y=x['labels'][sl]
  r=getcontrols(name,y)[0]
  q=np.load('reference/sweep_'+name+'.npz');pos=q['candidates'].tolist().index(15)
  R=np.vstack((r,q['loss'][pos].ravel())).reshape(4,8,-1).mean(2)
  X=x['loss'][:,sl].reshape(5,8,128).mean(-1)
  for i,key in enumerate(CODES):
   radii=[]
   for D in X[i]-R:
    A=np.vstack([np.c_[I,-I],np.c_[-I,-I],np.r_[-D,np.zeros(8)]])
    b=np.r_[u,-u,-np.log(1.02)]
    res=linprog(obj,A_ub=A,b_ub=b,A_eq=np.r_[np.ones(8),np.zeros(8)][None],b_eq=[1.],bounds=(0,None),method='highs')
    if not res.success:assert D.max()<np.log(1.02);continue
    radii.append(res.fun)
    if key=='F':
     assert all(np.delete(D,k).mean()<np.log(1.02) for k in range(8))
   assert abs(min(radii)-float(Fraction(j['models'][key][name]['radius_lower'])))<1.e-7
 print('40 linear programs verified. F stays below 2% under any single-window removal in either lot.')
if __name__=='__main__':run()
