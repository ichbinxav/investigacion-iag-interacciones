from mixed import *
import slices
from pathlib import Path
import shutil
root=Path(os.environ.get('WL26_ROOT','/tmp/wl26q'));root.mkdir(exist_ok=True,mode=0o700)
old=slices.name
slices.name=lambda t:root/old(t)
for l in range(28):
 p=root/f't{l}.w'
 if p.exists():continue
 with ThreadPoolExecutor(5) as pool:list(pool.map(fetch,jobs(l)))
 pack(l,get,str(root)+'/t')
 for t in jobs(l):slices.name(t).unlink()
