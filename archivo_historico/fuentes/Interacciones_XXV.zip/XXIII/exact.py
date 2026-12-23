from minimum import *
from pysat.solvers import Solver
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import csr_matrix
def solve(B,y):
 s=Solver(name='g4')
 q=np.arange(1,3*N+1).reshape(N,3)
 same=np.where(np.arange(1,4)<=y[:,None],q,-q)
 for r in q.tolist():
  s.add_clause([-r[1],r[0]]);s.add_clause([-r[2],r[1]])
 # An orientation can be omitted from both directions for at most B pairs
 start=N*3+1
 for k,(_,_,_,a,b) in enumerate(P):
  h=start+3*k
  s.add_clause([h,h+1,h+2])
  for i,j in zip(q[a].ravel().tolist(),q[b].ravel().tolist()):
   s.add_clause([-h,-i,j]);s.add_clause([-h-1,i,-j])
 for ix in combinations(range(len(P)),B+1):s.add_clause([-int(start+3*i+2) for i in ix])
 must=mandatory(y,B);free=np.flatnonzero(~must);L=len(free)
 for t in same[must].ravel().tolist():s.add_clause([t])
 s.add_clause((-same[free]).ravel().tolist())
 s.set_phases(same.ravel().tolist())
 rows=[];extra=[];history=[]
 for iteration in range(400):
  assumptions=same[free[extra]].ravel().tolist()
  if not s.solve(assumptions=assumptions):
   sol=np.r_[np.flatnonzero(must),free[extra]]
   print('OPT',B,len(sol),iteration,flush=True)
   np.savetxt(f'minimo{B}.csv',np.c_[sol,y[sol]],fmt='%d',delimiter=',',header='id,etiqueta',comments='')
   json.dump(history,open(f'rivales{B}.json','w'))
   break
  def model():return (np.array(s.get_model()[:3*N]).reshape(N,3)>0).sum(1)
  other=model();diff=other[free]!=y[free];n0=sum(diff)
  # shrink conflict by keeping all previously matching points fixed
  for i in np.flatnonzero(diff):
   if not diff[i]:continue
   keep=~diff;keep[i]=True
   if s.solve(assumptions=same[free[keep]].ravel().tolist()):
    other=model();diff=other[free]!=y[free]
  assert diff.any() and len(changes(other))<=B and not (other[must]!=y[must]).any()
  history.append({int(i):int(other[i]) for i in free[diff]})
  rows.append(diff)
  z=milp(np.ones(L),integrality=np.ones(L),bounds=Bounds(0,1),constraints=LinearConstraint(csr_matrix(np.array(rows,float)),1,np.inf),options={'mip_rel_gap':0})
  assert z.success;extra=np.flatnonzero(z.x>.5)
  if iteration%10==0:print(B,iteration,n0,sum(diff),len(extra),flush=True)
 s.delete()
if __name__=='__main__':
 for b in [1,2]:solve(b,read())
