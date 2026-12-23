"""Minimum certificate with known residual, exact finite set cover for compatible observations."""
from universal import *
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import csr_matrix
def solve(g,x):
 R=x-g.pred(x[g.a]);R[g.a]=0
 if np.any(abs(R)>g.amp+1e-10) or (abs(R[:,None]-R)>g.d+1e-10).any():return None
 h=g.pred(x[g.a]);h[g.a]=x[g.a]
 t=g.th-h
 ix=np.setdiff1d(np.flatnonzero((-g.amp<t)&(g.amp>=t)),g.a)
 if not len(ix):return []
 cand=np.setdiff1d(np.arange(g.p),g.a)
 D=g.d[ix,:][:,cand]
 W=np.where((R[ix]>=t[ix])[:,None],R[cand]-D>=t[ix,None],R[cand]+D<t[ix,None])
 C,indices=np.unique(W.T,axis=0,return_index=True)
 v=milp(np.ones(len(C)),integrality=np.ones(len(C)),bounds=Bounds(0,1),constraints=LinearConstraint(csr_matrix(C.T.astype(float)),1,np.inf),options={'mip_rel_gap':0})
 assert v.success
 ids=indices[v.x>.5]
 assert W[:,ids].any(1).all()
 return cand[ids].tolist()
