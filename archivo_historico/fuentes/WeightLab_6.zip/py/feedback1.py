"""One pass over calibration, match per-channel mean of post-residual states."""
from model import *
from pathlib import Path
import shutil,hashlib
C=np.load('cal.npy')
gold=[]
def record(l,x):
 gold.append(x.mean((0,1),dtype=np.float64));return x
t=Model(1000,'fp');t.adjust=record
t.hidden(C)
print('teacher',flush=True)
q=Model(1000,'mix')
shutil.copyfile(q.path,'1000_feedback.bin')
f=open('1000_feedback.bin','r+b')
stats=[]
def adjust(l,x):
 diff=gold[l]-x.mean((0,1),dtype=np.float64)
 key=f'gpt_neox.layers.{l}.mlp.dense_4h_to_h.bias'
 b=q.weight(key);orig=q.idx[key][0];o,n=orig[2:]
 assert n==1+2*len(b)
 val=(b+.5*diff).astype('<f2');f.seek(o);assert f.read(1)==b'F'
 f.write(val.tobytes())
 # Floating point associativity can change last digits when reopened
 row=val.astype('f')-b
 stats.append([float(np.linalg.norm(diff)),float(np.linalg.norm(diff-row))])
 return x+row
q.adjust=adjust;q.hidden(C);f.close()
print('calibrated',stats[-1],flush=True)
r=Model(1000,'feedback');assert r.bytes==q.bytes
d=r.eval(np.load('hold.npy')[::4])
d['norms']=stats
with open(r.path,'rb') as f:d['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
json.dump(d,open('billion_feedback.json','w'))
print(d,flush=True)
