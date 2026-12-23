from functools import lru_cache
import csv
def resolver(n,w,k):
 windows=[((1<<w)-1)<<i for i in range(n-w+1)]
 full=(1<<n)-1
 def open_mask(a,b):
  t=0
  for u in windows:
   if (u&a).bit_count()<k and (u&b).bit_count()<=w-k:t|=u
  return t&~(a|b)
 @lru_cache(None)
 def cert(x):
  return min(m.bit_count() for m in range(1<<n) if not open_mask(m&x,m&~x))
 @lru_cache(None)
 def solve(a,b):
  t=open_mask(a,b)
  if not t:
   free=full^(a|b);s=free;v=n
   while True:
    v=min(v,cert(a|s))
    if not s:break
    s=(s-1)&free
   return ((a|b).bit_count()-v,-1)
  t=full^(a|b)
  best=(n+1,-1)
  while t:
   j=t&-t;t-=j
   best=min(best,(max(solve(a|j,b)[0],solve(a,b|j)[0]),j))
  return best
 def evaluate(x,learn):
  a=b=0
  while open_mask(a,b):
   if learn:j=solve(a,b)[1]
   else:
    u=next(u for u in windows if (u&a).bit_count()<k and (u&b).bit_count()<=w-k)
    j=1<<((u&~(a|b)).bit_length()-1)
   if j&x:a|=j
   else:b|=j
  return (a|b).bit_count()-cert(x)
 opt=solve(0,0)[0];r=[evaluate(x,True) for x in range(1<<n)]
 g=[evaluate(x,False) for x in range(1<<n)]
 assert opt==max(r)
 return [n,w,k,opt,max(g),sum(r)/len(r),sum(g)/len(g)]
with open('minimax.csv','w') as f:
 z=csv.writer(f);z.writerow('n w k peor_optimo peor_reciente media_optimo media_reciente'.split())
 for n in range(4,10):
  for w in range(2,min(n,5)+1):
   for k in (1,2):z.writerow(resolver(n,w,k))
