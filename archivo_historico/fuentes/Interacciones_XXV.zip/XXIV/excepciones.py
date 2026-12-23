"""k is the allowed number of negatives above a positive.
e is the allowed number of positives violating that rule anywhere.
Processes the list in descending priority (array stored in ascending order)."""
import numpy as np,pandas as pd
from math import comb
from fractions import Fraction
def measure(n,ask,k,e):
 z=w=p=0
 for j in range(1,n+1):
  val=ask(n-j)
  if val:
   p+=1
   w+=int(z>k)
  else:z+=1
  if z>k and w==e:return j,p,w
 return n,p,w
def counts(y,k):
 a=y[::-1];p=int(a.sum());z=(1-a).cumsum()
 return p,int(sum(z[a==1]>k)),int(max(z[a==1],default=0))
def opt(n,p,k,w,e):
 if w>e:return -1
 return n if w<e else min(n,p+k+1)
def minimum_sample(n,r,kind='all',a=Fraction(1,20)):
 if not r:return 0
 lo=-1;hi=n;d=comb(n,r)
 while hi-lo>1:
  mid=(lo+hi)//2
  if kind=='all':ok=comb(mid,r)*a.denominator>=d*(a.denominator-a.numerator)
  else:ok=comb(n-mid,r)*a.denominator<=d*a.numerator
  if ok:hi=mid
  else:lo=mid
 return hi
def main():
 data=np.load('lotes.npz');details=[];summary=[];curves=[]
 for name in ['potencia','manchas','suciedad','secom']:
  batches=data[name+'_y']
  k=max(counts(t,0)[2] for t in batches[:19]);n=batches.shape[1]
  for mode,bud,e in [('aprendido',k,0),('margen',k+1,0),('libre',k,1),('libre2',k,2),('estricto',0,0),('una_inversion_por_positivo',1,0)]:
   for j,t in enumerate(batches[19:]):
    p,w,m=counts(t,bud);q,r,v=measure(n,t.__getitem__,bud,e)
    c=opt(n,p,bud,w,e)
    assert w<=e or r<p
    if w<=e:
     assert r==p and q>=c and (e>0 or q==c)
     assert w==v
    details.append([name,mode,j,n,p,bud,e,w,m,q,p-r,c])
  pre=[counts(t,0) for t in batches[19:]]
  for b in sorted(set([0,1,2,3,5,10,20,30,k,k+1]+[v[2] for v in pre])):
   if b>=n:continue
   q=p=fn=0
   for t,(pp,ww,mm) in zip(batches[19:],pre):
    a,r,_=measure(n,t.__getitem__,b,0)
    q+=a;p+=pp;fn+=pp-r
   curves.append([name,b,q,p,fn])
 f=pd.DataFrame(details,columns='fuente metodo lote n p k e infractores desplazamiento consultas omitidos minimo'.split())
 f.to_csv('excepciones.csv',index=False)
 for (name,k),v in f.groupby(['fuente','metodo'],sort=False):
  ok=v[v.minimo>=0]
  summary.append([name,k,v.k.iloc[0],v.e.iloc[0],v.n.sum(),v.p.sum(),v.consultas.sum(),v.omitidos.sum(),len(v)-len(ok),ok.consultas.sum(),ok.minimo.sum(),(ok.consultas==ok.minimo).sum(),len(ok)])
 g=pd.DataFrame(summary,columns='fuente metodo k e n p consultas omitidos invalidos consultas_validos minimo_validos optimos validos'.split())
 g.to_csv('resumen_excepciones.csv',index=False)
 pd.DataFrame(curves,columns='fuente k consultas p omitidos'.split()).to_csv('curvas.csv',index=False)
 print(g.to_string(index=False))
 pd.DataFrame([[n,r,minimum_sample(n,r),minimum_sample(n,r,'any')] for n in (32,1000,4096,10000) for r in (1,2,5,10,20)],columns=['n','r','todos_al_95','uno_al_95']).to_csv('azar.csv',index=False)
if __name__=='__main__':main()
