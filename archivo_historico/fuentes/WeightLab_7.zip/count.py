from model import *
import hashlib
m=Model(1000,'mix');s=Model(1000,'ref')
sel=json.load(open('partial.json'))['selected']
def count(out):
 idx=[];at=0;h=hashlib.sha256()
 def emit(b):
  nonlocal at
  h.update(b);at+=len(b)
  if out:out.write(b)
 order=z(np.argsort(m.mapping).astype('<u2').tobytes());idx.append(['_order',0,[0],0,len(order)]);emit(order)
 for k in m.idx:
  src=s if k in sel else m
  for i,sh,off,n in src.idx[k]:
   idx.append([k,i,sh,at,n]);src.file.seek(off);u=src.file.read(n);assert len(u)==n;emit(u)
 b=z(json.dumps(idx).encode());emit(b);emit(struct.pack('<I',len(b)))
 print('bytes',at,'bits',8*at/m.total,'hash',h.hexdigest())
count(open('1000_partial.bin','wb') if '--write' in sys.argv else None)
