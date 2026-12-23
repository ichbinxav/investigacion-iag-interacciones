from mixed import *
import slices,shutil
root=Path(os.environ.get('WL26_ROOT','/tmp/wl26q'));root.mkdir(exist_ok=True,mode=0o700)
def build_input():
 i,a,b,sh=entries['model.embed_tokens.weight']
 def part(t):
  f=root/('in%d'%t[1])
  if f.exists():return
  fetch(t);o,n=compress(slices.name(t).read_bytes(),sh[1]);o.tofile(f);slices.name(t).unlink()
 old=slices.name
 slices.name=lambda t:root/old(t)
 try:
  with ThreadPoolExecutor(3) as pool:list(pool.map(part,[(i,l,min(b,l+67108864)) for l in range(a,b,67108864)]))
 finally:slices.name=old
 with (root/'input.partial').open('wb') as out:
  for l in range(a,b,67108864):
   f=root/('in%d'%l);out.write(f.read_bytes());f.unlink()
 os.replace(root/'input.partial',root/'input.w')
if __name__=='__main__':build_input()
