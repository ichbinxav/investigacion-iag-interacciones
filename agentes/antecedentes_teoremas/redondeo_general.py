"""C_w (minimo de lecturas que cubren cada canal i al menos w_i veces) frente al techo de su relajacion lineal, para TODO w.
P=conv(subconjuntos de lecturas permitidas) es un politopo entero de dimension m. Si todo punto entero de kP es suma de k vertices
para k<=m-1, lo es para todo k. Prueba: z en kP es suma l_i v_i con m+1 vertices afinmente independientes y suma l_i=k.
Si algun l_i>=1, z-v_i esta en (k-1)P. Si todos l_i<1 entonces k<=m; para k=m, u=suma(1-l_i)v_i es entero y esta en P, luego es un
vertice y coincide con un v_i, lo que obliga a que los demas l valgan 1: contradiccion. Asi basta revisar k<=max(1,m-1)."""
import sys,itertools as it,json
from fractions import Fraction as F
from math import lcm
import numpy as np
from scipy.spatial import ConvexHull
def anticadenas(m,masks=None):
 M=masks or list(range(1,1<<m));full=(1<<m)-1
 def rec(i,Q,u):
  if i==len(M):
   if u==full:yield tuple(Q)
   return
  yield from rec(i+1,Q,u);q=M[i]
  if all(q&p not in(p,q) for p in Q):yield from rec(i+1,Q+[q],u|q)
 return rec(0,[],0)
def canon(Q,perms):return min(tuple(sorted(t[q] for q in Q)) for t in perms)
def tablas(m):
 out=[]
 for p in it.permutations(range(m)):out.append([sum(1<<p[i] for i in range(m) if q>>i&1) for q in range(1<<m)])
 return out
def caras(m,abajo):
 V=np.array([[q>>i&1 for i in range(m)] for q in abajo],dtype=np.int64)
 if m==1:return [((1,),1)]
 R=set()
 for e in ConvexHull(V.astype(float)).equations:
  a,b=e[:-1],-e[-1]
  if b<1e-9:continue # caras x_i>=0
  fr=[F(float(x/b)).limit_denominator(60) for x in a];L=1
  for x in fr:L=lcm(L,x.denominator)
  R.add((tuple(int(x*L) for x in fr),L))
 for a,b in R:assert (V@np.array(a)).max()<=b,(a,b) # validez exacta con enteros
 return sorted(R)
def revisa(m,Q,kmax):
 "devuelve lista de w (con w<=k por canal) cuyo minimo entero supera el techo"
 abajo=sorted({s for q in Q for s in range(q+1) if s&q==s});H=caras(m,abajo)
 E=[tuple(q>>i&1 for i in range(m)) for q in abajo]
 alc={(0,)*m};nivel={(0,)*m:0}
 for k in range(1,kmax+1):
  alc={tuple(a+b for a,b in zip(s,e)) for s in alc for e in E}
  for s in alc:nivel.setdefault(s,k)
 malos=[];n=0
 for w in it.product(range(kmax+1),repeat=m):
  c=max(-(-sum(x*y for x,y in zip(a,w))//b) for a,b in H) if any(w) else 0
  if c>kmax:continue
  n+=1;real=nivel.get(w)
  if real is None or real>c:malos.append((w,c,real))
  else:assert real==c,(Q,w,c,real) # la cota inferior es valida
 return malos,n
if __name__=='__main__':
 modo,m=sys.argv[1],int(sys.argv[2]);P=tablas(m);clases={}
 masks=None if modo=='todo' else [q for q in range(1,1<<m) if bin(q).count('1')<=2]
 if modo=='todo':
  for Q in anticadenas(m):clases[canon(Q,P)]=clases.get(canon(Q,P),0)+1
 else: # grafos (vertices aislados = lectura individual), clases por isomorfismo
  ar=[q for q in masks if bin(q).count('1')==2];vis=set()
  capa={()}
  while capa:
   vis|=capa;capa={canon(Q+(a,),P) for Q in capa for a in ar if a not in Q}-vis
  for Q in vis:
   u=0
   for q in Q:u|=q
   clases[tuple(sorted(Q+tuple(1<<i for i in range(m) if not u>>i&1)))]=1
 k=max(1,m-1);fall=[];tot=0
 for Q in sorted(clases):
  b,n=revisa(m,Q,k);tot+=n
  if b:fall.append(dict(Q=Q,ejemplos=b[:3],num=len(b)))
 print(json.dumps(dict(modo=modo,canales=m,k_max=k,familias_etiquetadas=sum(clases.values()) if modo=='todo' else None,clases=len(clases),demandas=tot,clases_que_fallan=len(fall),fallos=fall)))
