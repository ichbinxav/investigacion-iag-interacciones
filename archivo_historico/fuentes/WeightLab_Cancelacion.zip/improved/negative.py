from apply6 import *
import shutil
shutil.copyfile('70_chosen.bin','70_negative.bin')
m=Chosen()
_,_,off,n=Model(70,'chosen').idx['_shared'][0]
with open('70_negative.bin','r+b') as f:
 f.seek(off+n-4);f.write(struct.pack('<f',-1))
m.file.close()
m.file=open('70_negative.bin','rb');m.file.seek(off+n-4);m.t=struct.unpack('<f',m.file.read(4))[0]
assert m.t==-1.
for name in (['hold','ext'] if os.path.exists('ext.npy') else ['hold']):
 ids=np.load(name+'.npy');X=[]
 for b in np.array_split(ids,9 if name=='hold' else 8):
  x=m.hidden(b)
  X.append(x if name=='hold' else x.reshape(len(b),32,-1)[:,-1].copy())
 x=np.vstack(X);y=m.mapping[ids[:,1:].ravel() if name=='hold' else ids[:,-1]]
 den=np.full(len(y),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=truth.copy()
 for i,w in m.stream(K):
  for j in range(0,len(y),1024):
   sl=slice(j,j+1024);z=x[sl]@w.T;v=y[sl];ix=np.where((v>=i)&(v<i+len(w)))[0]
   truth[j+ix]=z[ix,v[ix]-i];den[sl]=np.logaddexp(den[sl],logsumexp(z,1))
   hi=z.max(1);pred[sl]=np.where(hi>mx[sl],i+z.argmax(1),pred[sl]);mx[sl]=np.maximum(mx[sl],hi)
 print(name,np.exp((den-truth).mean()),np.mean(pred==y),flush=True)
 np.save('negative_'+name,np.stack([den-truth,pred==y],axis=1))
