import itertools as it,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode=True
from functools import lru_cache
from redondeo_base import anticadenas
def traduccion(m,R):
 n=0;full=(1<<m)-1
 for Q in anticadenas(m):
  for r in range(1,R+1):
   cub=set();emp=set()
   for T in it.combinations_with_replacement(Q,r):
    cub.add(tuple(sum(q>>i&1 for q in T) for i in range(m)))
    emp.add(tuple(sum((full^q)>>i&1 for q in T) for i in range(m)))
   for w in it.product(range(r+1),repeat=m):
    a=any(all(x>=y for x,y in zip(c,w)) for c in cub)
    b=any(all(x<=r-y for x,y in zip(c,w)) for c in emp)
    assert a==b;n+=1
 return n
def f0(m):
 "profundidad exacta sin mentiras frente a estrella completa"
 @lru_cache(None)
 def D(S):
  if len(S)<=1:return 0
  b=99
  for i in range(m):
   A=frozenset(x for x in S if x>>i&1);B=S-A
   if A and B:b=min(b,1+max(D(A),D(B)))
  return b
 tot=exc=0;ej=None
 for k in range(1,2**m+1):
  for S in it.combinations(range(2**m),k):
   s=set(S);e=any(all(x^(1<<i) in s for i in range(m)) for x in S);d=D(frozenset(S));tot+=1
   assert not(e and d<m)
   if d==m and not e:
    exc+=1;ej=ej or [format(x,f'0{m}b') for x in S]
 return dict(m=m,conjuntos=tot,coste_m_sin_estrella=exc,ejemplo=ej)
print(json.dumps(dict(traduccion_casos=traduccion(4,3),f0=[f0(1),f0(2),f0(3)])))
