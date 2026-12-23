"""Exact minimum rank allowance by a cut for each possible end of the error prefix."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow
def exact_min(lo,hi,t,s,seq):
 l=lo[seq];u=hi[seq];a=t[seq];x=s[seq];negative=a>0
 forced_err=np.where(negative,l>=a,u<a)
 forced_ok=np.where(negative,u<a,l>=a)
 f=np.flatnonzero(forced_err)
 if not len(f):return -1
 last=f[-1]
 possible=np.flatnonzero(~(forced_err|forced_ok))
 best=int(last+1-len(f))
 if not len(possible) or best==0:return best
 # For a label 1 at i, threshold feasibility forces a 1 at j if a_i - d_ij >= a_j.
 aa=a[possible];xx=x[possible];m=len(aa);inf=len(a)+1
 implies=(aa[:,None]-abs(xx[:,None]-xx)>=aa[None,:]);np.fill_diagonal(implies,False)
 i0,j0=np.where(implies)
 # In the source side the binary label is 1. Earlier indices pay a unit if correct.
 # All indices after j must be correct. j is unconstrained.
 pref=np.cumsum(forced_ok)
 for j in np.r_[last,possible[possible>last]]:
  fixed=int(pref[j]-forced_ok[j])
  if fixed>=best:break
  costs=np.where(possible<j,1,np.where(possible>j,inf,0))
  source=np.where((possible<j)==negative[possible])[0]
  sink=np.where((possible<j)!=negative[possible])[0]
  left=np.r_[i0,np.full(len(source),m,dtype=int),sink]
  right=np.r_[j0,source,np.full(len(sink),m+1,dtype=int)]
  vals=np.r_[np.full(len(i0),inf,dtype=int),costs[source],costs[sink]]
  G=coo_matrix((vals,(left,right)),shape=(m+2,m+2)).tocsr()
  best=min(best,fixed+int(maximum_flow(G,m,m+1).flow_value))
 return best
