from ejecutar import *
from functools import lru_cache
def solve_book(X):
 p=len(X);masks={}
 for j,col in enumerate(X.T):
  u=sum((1<<i) for i,x in enumerate(col) if x)
  if u and u!=(1<<p)-1:masks[u]=j
 @lru_cache(None)
 def solve(s):
  if s.bit_count()<2:return 0,0,-1
  best=(100,100,-1);done=set()
  for m,j in masks.items():
   a=s&m;b=s^a
   if not a or not b or min(a,b) in done:continue
   done.add(min(a,b))
   i,x,_=solve(a);k,y,_=solve(b)
   best=min(best,(1+max(i,k),s.bit_count()+x+y,j))
  return best
 root=(1<<p)-1
 w,c,_=solve(root)
 lengths=[];base=[]
 for i,row in enumerate(X):
  for mode in [0,1]:
   s=root;k=0
   while s.bit_count()>1:
    if mode:j=masks[min(masks,key=lambda m:abs(2*(s&m).bit_count()-s.bit_count()))]
    else:j=solve(s)[2]
    s=sum(1<<b for b in range(p) if s>>b&1 and X[b,j]==row[j]);k+=1
   assert s==1<<i
   (base if mode else lengths).append(k)
 assert max(lengths)==w and sum(lengths)==c
 return [p,w,max(base),sum(lengths),sum(base)]
rows=[]
for name,f,Z,C,T,ids in tasks():
 # Known catalogue with up to 12 patterns. Every possible hidden index tested.
 X=np.unique(T>=np.quantile(Z,.9,axis=0),axis=0)
 X=X[np.random.default_rng(f+26).permutation(len(X))[:12]]
 rows.append([name,f,*solve_book(X)])
g=pd.DataFrame(rows,columns='base fold patrones minimo_peor voraz_peor consultas voraz'.split())
g.to_csv('catalogos.csv',index=False)
print(g.sum(numeric_only=True),sum(g.minimo_peor<g.voraz_peor))
