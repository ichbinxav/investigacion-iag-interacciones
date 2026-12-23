from itertools import combinations_with_replacement
def complete(n,z,history,e,B):
 assert B>=1
 need=lambda i:max(0,e+1-sum(bool(q&i) and (q&z)==(z&i) for q in history))
 tests=[];neg=[]
 for j in range(n):
  i=1<<j
  if i&z:tests.extend([i]*need(i))
  else:neg.append((i,need(i)))
 length=max([r for i,r in neg]+[(sum(r for i,r in neg)+B-1)//B])
 pools=[0]*length;t=0
 for i,r in neg:
  for _ in range(r):pools[t%length]|=i;t+=1
 return tests+pools
if __name__=='__main__':
 from functools import lru_cache
 count=0
 for B in (1,2,3):
  allowed=[q for q in range(1,8) if q.bit_count()<=B]
  for z in range(8):
   alternatives=[a for a in range(8) if a!=z]
   def dist(q):return tuple(int(bool(q&z)!=bool(q&a))for a in alternatives)
   def add(s,q):return tuple(max(0,r-v)for r,v in zip(s,dist(q)))
   @lru_cache(None)
   def solve(s):
    if not any(s):return 0
    return 1+min(solve(t)for t in (add(s,q)for q in allowed) if t!=s)
   for e in range(3):
    for h in range(5):
     for hist in combinations_with_replacement(allowed,h):
      s=(e+1,)*7
      for q in hist:s=add(s,q)
      plan=complete(3,z,hist,e,B)
      assert len(plan)==solve(s)
      for q in plan:assert q in allowed;s=add(s,q)
      assert not any(s);count+=1
 print(count)
