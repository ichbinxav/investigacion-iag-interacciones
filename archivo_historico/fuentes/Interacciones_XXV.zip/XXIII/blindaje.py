"""Use only the 577 answers and the input grid until the second round.
Look for alternative completions, then strengthen the inferred table.
"""
from minimum import *
from pysat.solvers import Solver
from pysat.card import CardEnc
def candidate(obs,B):
 box=bounds(obs,B)
 if box is None or np.any(box[0]!=box[1]):return None
 return box[0]
def build(obs,B):
 s=Solver(name='g4')
 q=np.arange(1,3*N+1).reshape(N,3)
 for i,(l,m,t) in enumerate(q.tolist()):
  s.add_clause([-m,l]);s.add_clause([-t,m])
  if obs[i]>=0:
   for j,a in enumerate((l,m,t)):s.add_clause([a if obs[i]>j else -a])
 cost=[]
 for k,(_,_,_,a,b) in enumerate(P):
  h=3*N+1+3*k
  s.add_clause([h,h+1,h+2]);cost.append(h+2)
  for i,j in zip(q[a].ravel().tolist(),q[b].ravel().tolist()):
   s.add_clause([-h,-i,j]);s.add_clause([-h-1,i,-j])
 s.append_formula(CardEnc.atmost(cost,bound=B,top_id=cost[-1]).clauses)
 return s,q
def risk(obs,y,B):
 out=[]
 with build(obs,B)[0] as s:
  q=np.arange(1,3*N+1).reshape(N,3)
  assert s.solve()
  for i in np.flatnonzero(obs<0):
   v=int(y[i])
   down=v>0 and s.solve(assumptions=[-int(q[i,v-1])])
   up=v<3 and s.solve(assumptions=[int(q[i,v])])
   out.append([i,v,down,up])
 return pd.DataFrame(out,columns=['id','pred','puede_bajar','puede_subir'])
def certify(obs,y,B):
 s,q=build(obs,B)
 with s:
  same=np.where(np.arange(1,4)<=y[:,None],q,-q)
  assert s.solve(assumptions=same.ravel().tolist())
  s.add_clause((-same).ravel().tolist())
  return not s.solve()
if __name__=='__main__':
 obs=np.full(N,-1);q=np.loadtxt('consultas.csv',delimiter=',',dtype=int,skiprows=1)
 obs[q[:,0]]=q[:,1]
 # The provisional hypothesis and all requests are computed before reading hidden labels.
 y=candidate(obs,1)
 assert y is not None and certify(obs,y,1)
 for B in [2,3]:
  r=risk(obs,y,B)
  r.to_csv('riesgo'+str(B)+'.csv',index=False)
  print(B,'ambiguas',sum(r.puede_bajar|r.puede_subir),'pueden ser vgood',sum((r.pred==2)&r.puede_subir),'pueden dejar de ser vgood',sum((r.pred==3)&r.puede_bajar),flush=True)
 M=mandatory(y,2)
 ix=np.flatnonzero(M&(obs<0))
 print('adicionales',len(ix),len(q)+len(ix),flush=True)
 ifobs=obs.copy();ifobs[ix]=y[ix]
 assert certify(ifobs,y,2)
 assert not certify(obs,y,2)
 twins=[]
 for i in np.flatnonzero(obs<0):
  for v in range(4):
   if v==y[i]:continue
   z=y.copy();z[i]=v
   if len(changes(z))<=2:twins.append((i,v))
 assert {i for i,v in twins}==set(ix)
 print('gemelas',len(twins),flush=True)
 pd.DataFrame(twins,columns=['id','etiqueta_alternativa']).to_csv('mutaciones.csv',index=False)
 oracle=read()
 newobs=obs.copy()
 newobs[ix]=oracle[ix]
 np.savetxt('segunda_ronda.csv',np.c_[ix,newobs[ix]],delimiter=',',fmt='%d',header='id,etiqueta',comments='')
 assert np.array_equal(newobs[ix],y[ix])
 assert certify(newobs,y,2) and np.array_equal(y,oracle)
 print('certificado',len(q)+len(ix),'errores',sum(y!=oracle),flush=True)
