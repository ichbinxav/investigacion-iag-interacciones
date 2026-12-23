import numpy as np,pandas as pd,itertools as it
from scipy.io import loadmat
from scipy.optimize import milp,LinearConstraint,Bounds
d=loadmat('corn.mat',simplify_cells=True)
y=d['propvals']['data']
tr=np.random.default_rng(22).permutation(80);tr,te=tr[:60],tr[60:]
Y=y>=np.quantile(y[tr],.8,axis=0)
rows=[]
for nm in ['m5spec','mp5spec','mp6spec']:
 x=d[nm]['data'];X=(x[:,:,None]>=np.quantile(x[tr],np.arange(1,16)/16,axis=0).T).sum(2)
 for idx in [tr,np.arange(80)]:
  i,j=np.triu_indices(len(idx),1);i,j=idx[i],idx[j];v=(Y[i]!=Y[j]).any(1);i,j=i[v],j[v]
  A=X[i]!=X[j];print(nm,len(idx),len(i),A.shape,A.sum(1).min(),flush=True)
  if not A.all(1).size or not A.any(1).all():continue
  C,ix=np.unique(A.T,axis=0,return_index=True);n=len(ix)
  z=milp(np.ones(n),integrality=np.ones(n),bounds=Bounds(0,1),constraints=LinearConstraint(C.T.astype(float),1,np.inf),options={'mip_rel_gap':0,'time_limit':30})
  if z.x is None:continue
  chosen=ix[z.x>.5];assert A[:,chosen].any(1).all()
  def key(k):return tuple(X[k,chosen])
  lookup={key(k):tuple(Y[k]) for k in idx}
  missing=sum(key(k) not in lookup for k in te);bad=sum(key(k) in lookup and tuple(Y[k])!=lookup[key(k)] for k in te)
  print(z.fun,z.mip_dual_bound,chosen,missing,bad,flush=True)
  rows.append([nm,len(idx),len(chosen),z.mip_dual_bound,chosen.tolist(),missing,bad])
pd.DataFrame(rows,columns='sensor n bandas limite indices desconocidos errores'.split()).to_csv('quantiles.csv',index=False)
