"""Optional streaming export. Never overwrite the original."""
from direct import *
import struct
r=json.load(open('test10.json'))
with open('fit.e8','rb') as f,open('candidate10.e8','xb') as out:
 b=f.read(20);out.write(b);_,a,c,_=struct.unpack('<4sIIQ',b);out.write(f.read(a+c))
 for k,(off,n,shape) in s.m.parts.items():
  l,size=struct.unpack('<HI',f.read(6));meta=f.read(l);assert f.tell()==off and size==n
  if k.endswith('mlp.down_proj.weight'):
   i=int(k.split('.')[2]);h,z=raw(i);ix=np.load('swap%d.npy'%i)[:r['choice']]
   v=z.ravel();v[ix],v[ix+1]=v[ix+1],v[ix]
   data=h+rans.encode(v[:,None]);f.seek(n,1)
  else:data=f.read(n)
  out.write(struct.pack('<HI',l,len(data)));out.write(meta);out.write(data)
 assert not f.read(1)
 assert out.tell()+os.path.getsize('q_trust.npz')==r['parts'][0]['bytes']
