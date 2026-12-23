from source16 import *
from pathlib import Path
src=Path(os.environ['R11']).absolute()/'raw'
src.mkdir(exist_ok=True,parents=True)
known={a[0]:a[-1] for l in open('download.log') if len(a:=l.split())==5}
def block(t):
 i,a,b,p=t
 f=src/p
 if f.exists() and f.stat().st_size==b-a:return
 for attempt in range(4):
  try:
   fetch((i,a,b,str(f)))
   break
  except Exception:
   if attempt==3:raise
   time.sleep(2)
 h=hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
 assert p not in known or known[p]==h
 print('verified',p,h,flush=True)
def process(l):
 if l>1:
  while not (src/('done'+str(l-2))).exists():time.sleep(2)
 if (src/('done'+str(l))).exists():return
 plans=[emb(j,l==28) for j in range(19)] if l in (-1,28) else list(spans(l))
 with cf.ThreadPoolExecutor(5) as pool:list(pool.map(block,plans))
 (src/('ready'+str(l))).touch()
if __name__=='__main__':
 for l in range(-1,29):process(l)
