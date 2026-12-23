"""Small independent rational checks of numerical inequalities used by the witness."""
from decimal import Decimal as D,getcontext
from certificate import *
def check():
 getcontext().prec=60
 v=upper_table()
 rng=np.random.default_rng(20261220)
 q=np.unique(np.r_[1,2,3,QP,QP-1,rng.integers(1,QP,500)])
 e=ent_table(q)
 for m in q:
  if m:assert D(int(e[m]))/QH<=(D(QP)/int(m)).ln()
 for i in np.r_[0,1,2,18*QZ,48*QZ,rng.integers(0,48*QZ,600)]:
  assert D(int(v[i]))/QE>=(-D(int(i))/QZ).exp()
 for z in [QE,2*QE-1,2*QE+1,152064*QE]+[int(x) for x in rng.integers(QE,152064*QE,size=500)]:
  assert D(lse_ub(z))/QH>=(D(z)/QE).ln()
 print('Enteros y Decimal a 60 dígitos, cotas verificadas.')
if __name__=='__main__':check()
