"""Brute-force tests. Independently search all query sets, rivals and optimal adaptive trees."""
from itertools import product,combinations
from functools import lru_cache
import csv
def run(n,plans):
 strings=list(product([0,1],repeat=n))
 def stats(y):
  g=[i-sum(y[:i]) for i in range(n) if y[i]]
  return (sum(g),[sum(h>k for h in g) for k in range(n)])
 aux=[stats(y) for y in strings]
 masks=[sum(s<<i for i,s in enumerate(y)) for y in strings]
 plus=[[j for j in range(len(strings)) if masks[j]&masks[i]==masks[i] and i!=j] for i in range(len(strings))]
 tested=states=gap=0
 for plan in plans:
  isinv=isinstance(plan,int)
  valid=[i for i,(d,a) in enumerate(aux) if (d<=plan if isinv else all(a[k]<=v for k,v in plan))]
  validset=set(valid)
  @lru_cache(None)
  def decision(S,Q):
   if len(S)==1:return (masks[S[0]]&~Q).bit_count()
   best=n-Q.bit_count()
   for j in range(n):
    if Q>>j&1:continue
    a=tuple(i for i in S if strings[i][j]);b=tuple(i for i in S if not strings[i][j])
    if not a or not b:continue
    best=min(best,1+max(decision(a,Q|1<<j),decision(b,Q|1<<j)))
   return best
  minimax=decision(tuple(valid),0)
  assert minimax==n # all-positive input must be confirmed
  for i in valid:
   tested+=1
   y=strings[i];p=sum(y)
   d,a=aux[i]
   if isinv:
    # Recompute the zero rule directly in descending indexing.
    needed=p+sum(u==0 and j-p<=plan-d for j,u in enumerate(y))
   else:
    kstar=min([k for k,v in plan if a[k]==v]+[n])
    needed=min(n,p+kstar+1)
   diffs=[masks[t]^masks[i] for t in plus[i] if t in validset]
   best=n
   for q in range(1<<n):
    if masks[i]&q!=masks[i] or q.bit_count()>=best:continue
    if all(q&x for x in diffs):best=q.bit_count()
   assert best==needed,(y,plan,best,needed)
   z=cost=0;w=[0]*n
   for j,u in enumerate(y):
    if u:
     cost+=z
     for k in range(z):w[k]+=1
    else:z+=1
    if (cost+z>plan if isinv else any(z>k and w[k]==e for k,e in plan)):break
   assert not any(y[j+1:]) and j+1>=best
   if not isinv and len(plan)==1 and plan[0][1]==0:assert j+1==best
   gap+=int(j+1>best)
   # Shorter prefixes cannot certify. Either a true positive is left or there is a compatible rival.
   if j>0:assert any(y[j:]) or any((x&((1<<j)-1))==0 for x in diffs)
  states+=decision.cache_info().currsize
 return [n,len(plans),tested,gap,states]
if __name__=='__main__':
 with open('verificacion.csv','w') as f:
  w=csv.writer(f);w.writerow(['n','clases','casos','prefijo_mayor','estados_arbol'])
  for n in range(1,9):
   plans=list(range(n*n//4+1))+[[(k,e)] for k in range(n) for e in range(3)]+[[(k,1),(l,0)] for k,l in combinations(range(n),2)]
   row=run(n,plans);w.writerow(row);print(row,flush=True)
