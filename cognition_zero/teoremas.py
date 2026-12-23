"""Comprobacion propia de dos afirmaciones de COGNITION ZERO, sin usar sus formulas para decidir.
estrella: Q(S,f) = (f+1)m+f  <=>  S contiene una estrella completa (preguntas de un bit).
rondas:   coste adaptativo con f rondas falsas = C_{f+1}+f (preguntas por grupos, todas las combinaciones posibles).
redondeo: C_r = ceil(r*rho) hasta m canales; contraejemplo con dos triangulos."""
import sys,itertools as it,math
from functools import lru_cache
from fractions import Fraction as F
def minimax(S,Q,f):
 "S mundos (enteros), Q mascaras; estado = mentiras restantes por mundo vivo"
 @lru_cache(None)
 def gana(e,d):
  if len(e)<=1:return True
  if d==0:return False
  for q in Q:
   ys={x&q for x,_ in e};ok=True
   for y in range(1<<m):
    if y&~q:continue
    h=tuple((x,r-((x&q)!=y)) for x,r in e if r-((x&q)!=y)>=0)
    if not gana(h,d-1):ok=False;break
   if ok:return True
  return False
 e=tuple((x,f) for x in S);d=0
 while not gana(e,d):d+=1
 return d
def C(Q,m,r):
 "cobertura minima con multiplicidad r, por anchura"
 fin=(r,)*m;V={(0,)*m};n=0
 while fin not in V:
  V={tuple(min(r,v+(q>>i&1)) for i,v in enumerate(s)) for s in V for q in Q};n+=1
 return n
def familias(m):
 T=range(1,1<<m)
 for k in range(1,len(T)+1):
  for Q in it.combinations(T,k):
   u=0
   for q in Q:u|=q
   if u==(1<<m)-1:yield Q
def anticadenas(m):
 M=list(range(1,1<<m))
 def rec(i,Q):
  if i==len(M):
   u=0
   for q in Q:u|=q
   if u==(1<<m)-1:yield tuple(Q)
   return
  yield from rec(i+1,Q);q=M[i]
  if all(q&p not in(p,q) for p in Q):yield from rec(i+1,Q+[q])
 return rec(0,[])
modo,m,f=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
if modo=='estrella':
 n=0
 for k in range(1,2**m+1):
  for S in it.combinations(range(2**m),k):
   q=minimax(S,[1<<i for i in range(m)],f);e=any(all(x^(1<<i) in S for i in range(m)) for x in S);B=(f+1)*m+f
   assert q<=B and (q==B)==e,(S,q);n+=1
 print('estrella m',m,'f',f,'conjuntos',n,'OK')
if modo=='rondas':
 n=0
 for Q in familias(m):
  a,b=minimax(range(1<<m),Q,f),C(Q,m,f+1)+f;assert a==b,(Q,a,b);n+=1
 print('rondas m',m,'f',f,'familias',n,'OK')
if modo=='redondeo':
 from scipy.optimize import linprog
 n=0
 for Q in anticadenas(m):
  r=linprog([1]*len(Q),A_ub=[[-(q>>i&1) for q in Q] for i in range(m)],b_ub=[-1]*m).fun;rho=F(r).limit_denominator(60);assert abs(rho-r)<1e-7
  for k in range(1,f+1):assert C(Q,m,k)==math.ceil(k*rho),(Q,k,rho)
  n+=1
 print('redondeo canales',m,'hasta r',f,'familias',n,'OK')
if modo=='seis':
 Q=[3,5,6,24,40,48];print('dos triangulos: C1..C4',[C(Q,6,r) for r in(1,2,3,4)],'una sola fraccion daria',[3*r for r in(1,2,3,4)])
