from fp_stream import Stream
from lexicon import *
import sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]);s=Stream()
_,M,C=lex();a=28344;s.seek(a)
arr=np.memmap(s.fp,mode='r',dtype='<f2',shape=(50304,2048));r=np.flatnonzero(C)
assert np.array_equal(arr[r],np.load(p/'rowsout.npy'))
assert list(s.hashes.values())[0]==json.load(open('rows1.json'))['28344-206073528']
mu=arr.mean(0,dtype=np.float32);np.save(p/'rowsmean.npy',mu)
print('mean norm',np.linalg.norm(mu),flush=True)
