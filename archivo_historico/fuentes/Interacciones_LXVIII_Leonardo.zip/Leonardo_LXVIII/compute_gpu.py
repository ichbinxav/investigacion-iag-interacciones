"""GPU verification and selective repair. Exact FP64 integer test cases, injected errors.
Comparison to known Freivalds-style projection, not a novelty claim."""
import argparse,json,time,statistics
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args()
import torch
assert torch.cuda.is_available()
dev='cuda';g=torch.Generator(device=dev).manual_seed(681122)
root=Path(a.out);root.mkdir(exist_ok=True,parents=True);path=root/'compute.jsonl'
assert not path.exists(),'use a new output directory'
def timed(fn):
 torch.cuda.synchronize();t=time.perf_counter();z=fn();torch.cuda.synchronize();return z,time.perf_counter()-t
def random(m,n):return torch.randint(-2,3,(m,n),device=dev,generator=g).to(torch.float64)
with torch.inference_mode(),open(path,'w') as f:
 for n in [512,1024,2048,4096]:
  for seed in range(3):
   A,B=random(n,n),random(n,n);truth=A@B
   torch.cuda.synchronize()
   for bad in [0,1,8,32]:
    C=truth.clone()
    indices=torch.randperm(n,device=dev,generator=g)[:bad]
    # Two equal-and-opposite corruptions in each affected row cancel a sum-only check.
    if bad:
     C[indices,0]+=16;C[indices,1]-=16
    _,reference=timed(lambda:A@B)
    for k in [4,8,16]:
     R=torch.randint(0,2,(n,k),device=dev,generator=g).to(torch.float64)
     def verify():
      badrows=(A@(B@R)!=C@R).any(dim=1).nonzero().flatten()
      fixed=C.clone()
      if len(badrows):fixed[badrows]=A[badrows]@B
      return fixed,badrows
     (fixed,found),elapsed=timed(verify)
     ok=bool(torch.equal(fixed,truth))
     print(json.dumps(dict(n=n,seed=seed,corrupt_rows=bad,projections=k,detected_rows=len(found),correct=ok,recompute_s=reference,verify_repair_s=elapsed,relative_saving=1-elapsed/reference,scenario='artificial compensated faults',dtype='float64')),file=f,flush=True)
   del A,B,truth,C
print(path)
