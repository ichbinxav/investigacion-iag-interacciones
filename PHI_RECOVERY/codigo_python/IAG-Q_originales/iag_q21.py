import random,json,time
r=random.Random(42); n=64; mask=(1<<n)-1
lib=[r.getrandbits(n) for _ in range(32)]
def parity(x):return x.bit_count()&1
results=[]
for q in (4,8,12,16,24):
 start=time.perf_counter(); cost=errors=learned=0; memory=[]
 for i in range(5000):
  a=r.choice(lib) if r.random()<.9 else r.getrandbits(n); b=r.randrange(2)
  xs=[r.getrandbits(n) for _ in range(q)]; ys=[parity(a&x) for x in xs]; cost+=q+1
  candidates=[c for c in memory if all(parity(c&x)==y for x,y in zip(xs,ys))]
  if len(candidates)==1: pred=candidates[0]
  else:
   # Actual coordinate queries, not access to the hidden coefficient vector.
   pred=sum(parity(a&(1<<j))<<j for j in range(n)); cost+=n; learned+=1
   if pred not in memory:memory.append(pred)
  errors+=pred!=a
 results.append(dict(q=q,queries=cost,errors=errors,relearned=learned,memory=len(memory),seconds=time.perf_counter()-start))
print(json.dumps(results,indent=2));open('/mnt/data/iag_q21_results.json','w').write(json.dumps(results,indent=2))
