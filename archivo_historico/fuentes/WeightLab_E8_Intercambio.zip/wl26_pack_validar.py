import os,sys,json,struct
from pathlib import Path
import numpy as np
root=Path('/mnt/data/WL26')
os.chdir(root)
sys.path.insert(0,str(root))
from core26 import Fresh,z,D
j=json.load(open('/tmp/wl26_e8_ampliado.json'))
a,b=j['joint']; choices={a:350,b:250}
raw={k:(root/f'70_wl{k}.bin').open('rb') for k in (250,300,350)}
ix={}
for k,f in raw.items():
 f.seek(-4,2);size=int.from_bytes(f.read(4),'little');f.seek(-4-size,2)
 ix[k]={ (row[0],row[1]):row for row in json.loads(D.decompress(f.read(size))) }
out=Path('/tmp/70_wl26_e8_intercambio.bin')
budget=(root/'70_wl300.bin').stat().st_size
new=[]
with out.open('wb') as f:
 for name,i,shape,off,n in ix[300].values():
  k=choices.get(name,300)
  _,_,s,p,n=ix[k][name,i]
  assert s==shape
  new.append([name,i,s,f.tell(),n])
  raw[k].seek(p);f.write(raw[k].read(n))
 data=z(json.dumps(new).encode())
 pad=budget-f.tell()-len(data)-4
 assert pad>=0,pad
 f.write(bytes(pad));f.write(data+struct.pack('<I',len(data)))
assert out.stat().st_size==budget
os.chdir('/tmp')
m=Fresh('wl26_e8_intercambio')
r=m.eval(np.load(root/'hold.npy')[:6,:65])
assert abs(r['ppl']-j['metrics']['hold']['conjunto']['ppl'])<0.002
print('archivo recargado',out.stat().st_size,'bytes',r['ppl'],'PPL',r['accuracy'],flush=True)
