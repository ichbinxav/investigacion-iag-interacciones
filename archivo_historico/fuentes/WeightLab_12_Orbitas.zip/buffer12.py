"""Lossless optional temporary storage, independent of the model format."""
from get12 import *
import numpy as np
from functools import lru_cache
@lru_cache(maxsize=9)
def unpack(p):
 import zstandard
 f=src/(p+'.scratch')
 a=zstandard.ZstdDecompressor().decompress(f.read_bytes())
 a=np.frombuffer(a,'u1').reshape(2,-1).T.copy().view('<u2').ravel()
 assert hashlib.sha256(a).hexdigest()==known[p]
 return a
def read_segment(p,t,n):
 if (src/p).is_file():return np.memmap(src/p,'<u2','r',offset=t,shape=(n,))
 return unpack(p)[t//2:t//2+n]
if __name__=='__main__':
 from attest12 import verify,A,wait
 import zstandard,sys
 for l in range(int(sys.argv[1])):
  wait(src/('ready'+str(l)));wait(A/f'x{l+1}.npy')
  done=verify()
  r=0
  for i,a,b,p in spans(l):
   if not (src/p).exists():continue
   assert p in done
   x=np.fromfile(src/p,'u1').reshape(-1,2)
   f=src/(p+'.scratch')
   f.write_bytes(zstandard.ZstdCompressor(level=1).compress(x.T.copy()))
   assert np.array_equal(unpack(p).view('u1'),x.ravel())
   r+=x.size-f.stat().st_size
   (src/p).unlink()
   del x
  print('compact',l,r,flush=True)
