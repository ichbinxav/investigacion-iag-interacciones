from slices import *
from block import bf,parts
import ctypes as C,time
lib=C.CDLL('./three.so');P=C.c_void_p
lib.three.argtypes=[P,P,P,C.c_int,C.c_int,P]
lib.restore.argtypes=[P,P,C.c_int]
def compress(raw,d,probe=None):
 a=np.frombuffer(raw,'<u2');assert a.size%8192==0
 y=np.empty((a.size//8192,3056),'u1')
 n=lib.three(a.ctypes.data,y.ctypes.data,None,len(y),d,probe.ctypes.data if probe is not None else None)
 return y,n
def restore(raw):
 a=np.frombuffer(raw,'u1');assert a.size%3056==0
 v=np.empty(a.size//3056*8192,'f');lib.restore(a.ctypes.data,v.ctypes.data,len(v)//8192)
 return v
def pack(l,loader,tag='t'):
 prefix=f'model.layers.{l}.';path=Path(tag+str(l)+'.w')
 rng=np.random.default_rng(26+l);swaps=0
 if l:x=np.load('state%d.npy'%(l-1),mmap_mode='r')[0,:96].copy()
 else:x=np.load('inputs.npy')[:96]
 x=x/np.sqrt((x*x).mean(1,keepdims=True)+1e-6)
 probe=np.ascontiguousarray((rng.choice([-1,1],(4,96))@x)/np.sqrt(96),'f')
 probe/=np.sqrt(np.mean(probe*probe))
 with path.with_suffix('.tmp').open('wb') as f:
  for k,h in parts.items():
   raw=loader(prefix+k);sh=h['shape']
   if len(sh)==1:f.write(raw);continue
   p=None if ('o_proj' in k or 'down_proj' in k) else probe
   out,c=compress(raw,sh[1],p);swaps+=c
   f.write(out)
 os.replace(path.with_suffix('.tmp'),path)
 print('packed',l,swaps,path.stat().st_size,flush=True)
def retain():
 for n in range(14,28):
  while not Path(f'state{n-1}.npy').exists():time.sleep(1)
  paths=[Path('keep'+str(name(t))) for t in jobs(n)]
  while not all(p.exists() for p in paths) and not Path(f'state{n}.npy').exists():time.sleep(1)
  if all(p.exists() for p in paths):
   import slices
   old=slices.name
   slices.name=lambda t:Path('keep'+str(old(t)))
   try:pack(n,get)
   finally:slices.name=old
  for p in paths:p.unlink(missing_ok=True)
if __name__=='__main__':retain()
