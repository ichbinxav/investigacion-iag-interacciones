"""Clases (salvo renombrar canales) de anticadenas que cubren n<=6 canales, con certificado exacto para cada una.
Uso: generar.py n salida.jsonl.gz . Los decimales de HiGHS solo proponen; todo se comprueba con enteros."""
import sys,json,gzip,itertools as it,time
from fractions import Fraction as F
from math import lcm,gcd
import numpy as np
from numba import njit
from scipy.optimize import linprog
n=int(sys.argv[1]);sal=sys.argv[2];U=(1<<n)-1
def pm(p,q):return sum(1<<p[i] for i in range(n) if q>>i&1)
PER=list(it.permutations(range(n)))
TP=np.array([[pm(p,q) for q in range(1<<n)] for p in PER],dtype=np.uint64)
@njit(cache=False)
def canon(E,k,TP):
 best=np.uint64(0xFFFFFFFFFFFFFFFF);aut=0
 for i in range(TP.shape[0]):
  b=np.uint64(0)
  for j in range(k):b|=np.uint64(1)<<TP[i,E[j]]
  if b<best:best=b;aut=1
  elif b==best:aut+=1
 return best,aut
def dec(b):return [q for q in range(1<<n) if b>>q&1]
def clases():
 "todas las anticadenas de conjuntos no vacios, por adicion de un conjunto cada vez"
 M=range(1,1<<n);niv={0:None};todas={}
 while niv:
  sig={}
  for b in niv:
   Q=dec(b)
   for q in M:
    if all(q&p!=q and q&p!=p for p in Q):
     E=np.array(Q+[q],dtype=np.int64);c,a=canon(E,len(E),TP);sig[int(c)]=int(a)
  todas.update(sig);niv=sig
 return todas
def dual_primal(Q):
 "rho exacto: devuelve (p,q,pesos t,D)"
 A=np.array([[q>>i&1 for q in Q] for i in range(n)],float)
 d=linprog(-np.ones(n),A_ub=A.T,b_ub=np.ones(len(Q)),method='highs-ds')
 for lim in(60,2000):
  w=[F(float(v)).limit_denominator(lim) for v in d.x];L=lcm(*[v.denominator for v in w]);t=[int(v*L) for v in w]
  if min(t)>=0 and max(sum(t[i] for i in range(n) if q>>i&1) for q in Q)<=L:break
 else:raise SystemExit(('dual',Q))
 g=gcd(L,*t);t=[v//g for v in t];L//=g
 r=F(sum(t),L)
 pr=linprog(np.ones(len(Q)),A_ub=-A,b_ub=-np.ones(n),method='highs-ds')
 for lim in(60,2000):
  x=[F(float(v)).limit_denominator(lim) for v in pr.x]
  if sum(x)==r and all(sum(x[k] for k,q in enumerate(Q) if q>>i&1)>=1 for i in range(n)):break
 else:raise SystemExit(('primal',Q))
 return r,t,L,x
def plan(Q,t,D,r,N):
 "lista de N preguntas que cubre r veces cada canal, o None (busqueda completa; poda por pesos t)"
 malo=set()
 def rec(d,k):
  if max(d)<=0:return []
  if k*D<sum(a*b for a,b in zip(t,d)) or (d,k) in malo or k<max(d):return None
  i=min((i for i in range(n) if d[i]>0),key=lambda i:(gr[i],-d[i]))
  for q in Q:
   if q>>i&1:
    s=rec(tuple(max(0,v-(q>>j&1)) for j,v in enumerate(d)),k-1)
    if s is not None:return [q]+s
  malo.add((d,k));return None
 gr=[sum(q>>i&1 for q in Q) for i in range(n)]
 return rec((r,)*n,N)
if __name__=='__main__':
 t0=time.time();cl=clases();cub=[(b,a) for b,a in sorted(cl.items()) if not (U&~__import__('functools').reduce(int.__or__,dec(b)))]
 print('n',n,'clases que cubren',len(cub),'etiquetadas',sum(len(PER)//a for _,a in cub),'s',round(time.time()-t0,1),flush=True)
 mal=0
 with gzip.GzipFile(sal,'wb',mtime=0) as g:
  for b,a in cub:
   Q=dec(b);r,t,D,x=dual_primal(Q);q=r.denominator;P=[];falla=[]
   for j in range(1,q+1):
    N=-(-j*r.numerator//q);s=plan(Q,t,D,j,N);e=0
    while s is None:e+=1;s=plan(Q,t,D,j,N+e)
    P.append(s)
    if e:falla.append([j,e])
   mal+=bool(falla)
   g.write((json.dumps(dict(n=n,Q=Q,aut=a,p=r.numerator,q=q,t=t,D=D,x=[str(v) for v in x],planes=P,falla=falla),separators=(',',':'))+'\n').encode())
 print('fallan',mal,'s',round(time.time()-t0,1))
