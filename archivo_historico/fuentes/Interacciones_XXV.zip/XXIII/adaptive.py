"""Partial orders are inferred from one-coordinate comparisons. No use of Y inside learn."""
from zipfile import ZipFile
from itertools import product,combinations
import csv,io,numpy as np,pandas as pd,json
# arbitrary order of codes; no sign constraint
levels=[['low','med','high','vhigh']]*2+[['2','3','4','5more'],['2','4','more'],['small','med','big'],['low','med','high']]
names=['compra','mantenimiento','puertas','plazas','maletero','seguridad']
labels=['unacc','acc','good','vgood']
dims=tuple(map(len,levels));grid=np.array(list(product(*map(range,dims))));N=len(grid)
P=[]
for i,s in enumerate(dims):
 for u,v in combinations(range(s),2):P.append((i,u,v,np.flatnonzero(grid[:,i]==u),np.flatnonzero(grid[:,i]==v)))
def evidence(obs):
 seen=[];conf=[];witness={}
 for k,(i,u,v,a,b) in enumerate(P):
  q=(obs[a]>=0)&(obs[b]>=0)
  inc=np.where(q&(obs[a]<obs[b]))[0];dec=np.where(q&(obs[a]>obs[b]))[0]
  witness[k]=[(int(a[t]),int(b[t])) for t in (list(inc[:1])+list(dec[:1]))]
  if len(inc)*len(dec):conf.append(k)
  elif len(inc):seen.append((k,i,u,v))
  elif len(dec):seen.append((k,i,v,u))
 return seen,conf,witness
def bounds(obs,B):
 arcs,C,_=evidence(obs)
 if B<len(C):return None
 low=np.full(N,3);high=np.zeros(N,int);feas=0
 # dropping the maximum allowed covers smaller deletion sets too
 for skip in combinations(range(len(arcs)),min(len(arcs),B-len(C))):
  lo=np.maximum(obs,0);hi=np.where(obs<0,3,obs)
  rel=[np.eye(s,dtype=bool) for s in dims]
  for j,(_,i,u,v) in enumerate(arcs):
   if j not in skip:rel[i][u,v]=1
  for i,A in enumerate(rel):
   for j in range(len(A)):A |= A[:,[j]]&A[[j],:]
   for u,v in zip(*np.where(A)):
    if u!=v:
     a=lo.reshape(dims).swapaxes(i,0);b=hi.reshape(dims).swapaxes(i,0)
     np.maximum(a[v],a[u],out=a[v]);np.minimum(b[u],b[v],out=b[u])
  if (lo>hi).any():continue
  feas+=1;low=np.minimum(low,lo);high=np.maximum(high,hi)
 if not feas:return None
 return low,high
def learn(oracle,B,seed):
 rng=np.random.default_rng(seed);obs=np.full(N,-1);log=[]
 def measure(ids):
  for key in ids:
   if obs[key]<0:obs[key]=oracle(key);log.append(int(key))
 for point in rng.choice(N,size=12,replace=False):
  measure(np.flatnonzero((grid!=grid[point]).sum(1)<=1))
 while True:
  box=bounds(obs,B)
  if box is None:return obs,None,log
  lo,hi=box;gap=hi-lo
  if not gap.any():return obs,lo,log
  ids=np.flatnonzero(gap>0);measure(rng.choice(ids,size=min(len(ids),16),replace=False,p=gap[ids]/gap.sum()))
def changes(y):
 return {k for k,(_,_,_,a,b) in enumerate(P) if np.any(y[a]>y[b]) and np.any(y[a]<y[b])}
def read():
 with ZipFile('car.zip') as z:rows=list(csv.reader(io.TextIOWrapper(z.open('car.data'))))
 D={tuple(a.index(b) for a,b in zip(levels,row)):labels.index(row[-1]) for row in rows}
 return np.array([D[tuple(x)] for x in grid])
if __name__=='__main__':
 Y=read();out=[]
 for B in [0,1,2]:
  for seed in [23]+list(range(10)):
   obs,h,log=learn(Y.__getitem__,B,seed)
   arcs,c,w=evidence(obs)
   print(B,seed,len(log),len(arcs),c,None if h is None else sum(h!=Y),flush=True)
   out.append([B,seed,len(log),len(c),h is None,None if h is None else sum(h!=Y),None if h is None else sum((h!=3)&(Y==3))])
   if B==1 and seed==23:
    assert h is not None
    np.savetxt('consultas.csv',np.c_[log,obs[log]],delimiter=',',header='id,etiqueta',comments='',fmt='%d')
    pd.DataFrame([[names[i],levels[i][u],levels[i][v],sum(h[a]<h[b]),sum(h[a]>h[b]),sum(h[a]==h[b]),w[k]] for k,(i,u,v,a,b) in enumerate(P)],columns='variable desde hasta subidas bajadas empates testigos'.split()).to_csv('restricciones.csv',index=False)
    # Construct explicit alternative with smallest reversal count among single changes
    best=(99,)
    for key in np.flatnonzero(obs<0):
     for val in range(4):
      if h[key]==val:continue
      alt=h.copy();alt[key]=val
      candidate=(len(changes(alt)),int(key),int(val),sorted(changes(alt)))
      if candidate<best:best=candidate
    print('alternative',best,grid[best[1]],h[best[1]],flush=True)
    json.dump(best,open('alternativa.json','w'))
    np.savetxt('estimado.csv',np.c_[grid,h,obs],fmt='%d',delimiter=',',header=','.join(names+['estimado','observado']),comments='')
 pd.DataFrame(out,columns='B semilla consultas conflictos rechazado errores omitidos_vgood'.split()).to_csv('robustez.csv',index=False)
