"""Recompute the evidence ledger for source tensors before releasing scratch copies."""
from env12 import *
def verify():
 jobs=[emb(j,k) for k in (False,True) for j in range(19)]+[p for l in range(28) for p in spans(l)]
 assert sum(t[2]-t[1] for t in jobs)==2*P and len(jobs)==264 and len(info)==339
 dest=Path('ranges12.tsv');seen=set()
 if dest.exists():
  for line in dest.read_text().splitlines():
   p,i,a,b,h=line.split();assert h==known[p];seen.add(p)
 with open(dest,'a') as f:
  for i,a,b,p in jobs:
   path=src/p
   if p not in seen and path.is_file() and path.stat().st_size==b-a:
    h=hashlib.file_digest(open(path,'rb'),'sha256').hexdigest()
    assert h==known[p]
    print(p,i,a,b,h,sep='\t',file=f,flush=True)
    seen.add(p)
 print('Verified',len(seen),'of',len(jobs))
 return seen
if __name__=='__main__':
 done=verify()
 if '--free-emb' in sys.argv:
  assert (A/'x0.npy').exists() and (out/'eready').exists() and (src/'ready-1').exists()
  for j in range(19):
   p=f'E{j}'
   assert p in done and (out/(p+'.e8')).exists()
   (src/p).unlink(missing_ok=True)
