"""C_r = ceil(r*rho) para TODO r>=0 y toda familia que cubre m<=5 canales. Sin usar pruebas.jsonl ni los planes de H118.
Basta comprobar r=1..q, con q el menor orden con C_q = q*rho: para r=kq+j, C_r <= k*q*rho+C_j = ceil(r*rho), y C_r >= r*rho siempre.
rho se acota por abajo con pesos racionales y comprobados en aritmetica exacta (dual), y por arriba con el propio plan de orden q.
Se recorren las anticadenas salvo cambio de nombre de los canales y se cuentan con su orbita, para casar con las 7.020."""
import sys,itertools as it,math
from fractions import Fraction as F
from scipy.optimize import linprog
def anti(m):
 M=range(1,1<<m)
 def rec(i,Q):
  if i==1<<m:
   u=0
   for q in Q:u|=q
   if u==(1<<m)-1:yield frozenset(Q)
   return
  yield from rec(i+1,Q)
  if all(i&p not in(i,p) for p in Q):yield from rec(i+1,Q+[i])
 return rec(1,[])
def C(Q,m,R):
 "coberturas minimas de orden 1..R por anchura"
 V={(0,)*m};n=0;out={}
 while len(out)<R:
  V={tuple(min(R,v+(q>>i&1)) for i,v in enumerate(s)) for s in V for q in Q};n+=1
  best=max(min(s) for s in V)
  for r in range(1,best+1):out.setdefault(r,n)
  # poda: quitar estados dominados
  L=sorted(V,key=sum,reverse=True);K=[]
  for s in L:
   if not any(all(a>=b for a,b in zip(k,s)) for k in K):K.append(s)
  V=set(K)
 return out
total=0
for m in range(1,int(sys.argv[1])+1):
 P=list(it.permutations(range(m)));vis=set();fam=cl=0;qs={}
 for Q in anti(m):
  fam+=1
  if Q in vis:continue
  cl+=1
  vis|={frozenset(sum(1<<p[i] for i in range(m) if q>>i&1) for q in Q) for p in P}
  y=linprog([-1]*m,A_ub=[[q>>i&1 for i in range(m)] for q in Q],b_ub=[1]*len(Q),method='highs-ds').x
  y=[F(v).limit_denominator(50) for v in y];assert all(v>=0 for v in y) and all(sum(y[i] for i in range(m) if q>>i&1)<=1 for q in Q)
  rho=sum(y);q=rho.denominator;c=C(Q,m,q)
  while c[q]!=q*rho:q+=rho.denominator;assert q<40;c=C(Q,m,q)
  for r in c:assert c[r]==math.ceil(r*rho),(sorted(Q),r,rho,c)
  qs[q]=qs.get(q,0)+1
 total+=fam;print('canales',m,'familias',fam,'clases',cl,'orden q necesario',dict(sorted(qs.items())),'OK para todo r',flush=True)
print('total',total)
