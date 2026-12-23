from itertools import product,combinations_with_replacement
total=0;gap=0;worst=0
for n in range(1,8):
 for w in combinations_with_replacement(range(1,4),n):
  masks=list(range(2**n))
  cost=[sum(v for j,v in enumerate(w) if m>>j&1) for m in masks]
  for K in range(sum(w)+1):
   feasible=[m for m in masks if cost[m]<=K]
   for m in feasible:
    k=K;q=0
    for j,v in enumerate(w):
     if v>k:break
     q+=1;k-=v*((m>>j)&1)
    needed=sum(1<<j for j,v in enumerate(w) if (m^(1<<j)) in feasible)
    assert q>=needed.bit_count()
    gap+=q>needed.bit_count();worst=max(worst,q-needed.bit_count())
    assert all((m^alt)&needed for alt in feasible if alt!=m)
    total+=1
print(total,gap,worst)
