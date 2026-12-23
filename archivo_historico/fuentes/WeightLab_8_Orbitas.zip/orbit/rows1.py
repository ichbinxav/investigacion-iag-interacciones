from fp_stream import Stream
from lexicon import *
import sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]);s=Stream()
_,M,C=lex()
for a,sel,k in [(206073528,M>0,'in'),(28344,C,'out')]:
 r=np.flatnonzero(sel);s.seek(a)
 arr=np.memmap(s.fp,mode='r',dtype='<f2',shape=(50304,2048));np.save(p/('rows'+k+'.npy'),arr[r]);del arr
json.dump(s.hashes,open('rows1.json','w'))
