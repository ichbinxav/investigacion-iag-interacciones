import random,math,json,time
r=random.Random(42);n=64;lib=[r.getrandbits(n) for _ in range(32)]; tasks=[(r.choice(lib) if r.random()<.9 else r.getrandbits(n),r.randrange(2)) for _ in range(5000)]
def run(delta):
 rng=random.Random(123); mem=set(); cost=err=learn=0; start=time.perf_counter()
 for a,b in tasks:
  def query(x):return ((a&x).bit_count()&1)^b
  base=query(0);cost+=1; candidates=list(mem)
  # Candidate selection and independent verification are separate.
  while len(candidates)>1:
   x=rng.getrandbits(n);y=query(x)^base;cost+=1
   candidates=[c for c in candidates if ((c&x).bit_count()&1)==y]
  pred=candidates[0] if candidates else None
  if pred is not None:
   for _ in range(math.ceil(math.log2(1/delta))):
    x=rng.getrandbits(n);cost+=1
    if query(x)^base != ((pred&x).bit_count()&1):pred=None;break
  if pred is None:
   pred=sum((query(1<<j)^base)<<j for j in range(n));cost+=n;learn+=1;mem.add(pred)
  err+=pred!=a
 return dict(delta=delta,queries=cost,errors=err,learned=learn,memory=len(mem),seconds=time.perf_counter()-start)
res=[run(d) for d in (1e-3,1e-6,1e-9)];print(res);open('/mnt/data/iag_q22_results.json','w').write(json.dumps(res,indent=2))
