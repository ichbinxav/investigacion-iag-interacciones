"""Transductive threshold learner. No counter of positive labels."""
import numpy as np
from itertools import combinations
def formulas(a,r):
 # Raw integer scores. Each proposal includes a strictly positive uncertainty radius.
 names=list(a);prec=np.array(r)
 scale=round(1/min(prec))
 X=np.rint(a.to_numpy(dtype=float).T*scale).astype('i8')
 R=np.rint(prec*scale).astype('i8')
 M=np.max(np.abs(X),axis=1)
 for i,x in enumerate(X):
  yield names[i],x,int(R[i])
 for i,j in combinations(range(len(X)),2):
  x,z=X[i],X[j];u,v=names[i],names[j]
  yield u+' + '+v,x+z,int(R[i]+R[j])
  yield u+' - '+v,x-z,int(R[i]+R[j])
  yield u+' * '+v,x*z,int(M[i]*R[j]+M[j]*R[i]+R[i]*R[j])
def prepare(a,r):
 base=[];seeds=set()
 for name,x,d in formulas(a,r):
  seeds.update((int(np.argmax(x)),int(np.argmin(x))))
  base.append((name,d))
 return base,np.array(sorted(seeds),dtype=int)
INF=10**17
def limits(z,u):
 q=int(z[u==0].max(initial=-INF));p=int(z[u==1].min(initial=INF))
 return q,p
def feasible(z,u,r):
 q,p=limits(z,u)
 return q-p<2*r
def classify(a,r,S,answer,mult=1,trace=False):
 # answer(ids) is the ONLY way for this algorithm to access labels.
 n=len(a);seen=np.full(n,-1,dtype='i1');queries=[]
 def ask(ids):
  ids=np.asarray(ids,dtype=int);fresh=ids[seen[ids]<0]
  if len(fresh):
   seen[fresh]=answer(fresh);queries.append(fresh.copy())
  return seen[ids]
 ask(S)
 pool=[];surv=0;events=[]
 for j,(name,x,d) in enumerate(formulas(a,r)):
  for sign in [1,-1]:
   R=int(d*mult)
   if not feasible(sign*x[S],seen[S],R):continue
   surv+=1;idx=np.flatnonzero(seen>=0)
   if not feasible(sign*x[idx],seen[idx],R):continue
   z=x if sign>0 else -x
   pfx=('+' if sign==1 else '-')+'('+name+')'
   order=np.argsort(z,kind='stable')
   lo=-1;hi=n
   while hi-lo>1:
    mid=(hi+lo)//2
    if ask([order[mid]])[0]:hi=mid
    else:lo=mid
   idx=np.flatnonzero(seen>=0);q,p=limits(z[idx],seen[idx])
   if q-p>=2*R:continue
   # Directly query all points whose two labels are still possible under this formula.
   left=np.searchsorted(z, q-2*R,side='right',sorter=order)
   right=np.searchsorted(z,p+2*R,side='left',sorter=order)
   ask(order[left:right])
   idx=np.flatnonzero(seen>=0);q,p=limits(z[idx],seen[idx])
   if q-p>=2*R:continue
   pred=(z>=p+2*R).astype('i1');pred[idx]=seen[idx]
   pool.append((pfx,pred))
   events.append((pfx,R,q,p))
 # Each retained formula now determines all its labels. Later queries may refute it.
 while pool:
  idx=np.flatnonzero(seen>=0)
  pool=[(k,v) for k,v in pool if np.array_equal(v[idx],seen[idx])]
  if not pool:break
  ref=pool[0][1]
  split=next((v for k,v in pool[1:] if not np.array_equal(ref,v)),None)
  if split is None:break
  ask([int(np.argmax(ref!=split))])
 pre=int((seen>=0).sum())
 if not pool:ask(np.flatnonzero(seen<0))
 return (pool[0][1] if pool else seen.copy()),np.concatenate(queries),[k for k,v in pool],surv,pre,events
def full(a,r,y,mult):
 # Ex-post only. Check which hypotheses were actually true and mark mandatory labels.
 valid=[];mandatory=np.zeros(len(y),bool)
 for name,x,d in formulas(a,r):
  R=int(d*mult)
  for sign in [1,-1]:
   z=x if sign==1 else -x
   q,p=limits(z,y)
   if q-p<2*R:
    valid.append(('+' if sign==1 else '-')+'('+name+')')
    mandatory|=np.where(y==0,z>q-2*R,z<p+2*R)
 return valid,mandatory
def leftover(a,r,y,mult,M,valid):
 missed=[];idx=np.flatnonzero(M)
 for name,x,d in formulas(a,r):
  for sign in (1,-1):
   if feasible(sign*x[idx],y[idx],d*mult):
    f=('+' if sign==1 else '-')+'('+name+')'
    if f not in valid:missed.append(f)
 return missed

