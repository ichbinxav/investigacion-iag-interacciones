"""Cross-fitted activation offsets. No training on evaluation data."""
from adjunct12 import *
HEADER=struct.pack('<8s6I',b'WL12CV01',28,2,D,T,2,0)
EXTRA=len(HEADER)+28*2*D*2
def shrink(r):
 # Six contexts, one first-token coordinate or mean across remaining positions.
 assert r.shape[0]==6 and r.shape[1]==D
 other=(r.sum(0)-r)/5
 norm2=float(np.sum(other**2))
 t=float(np.clip((other*r).sum()/max(norm2,1.e-32),0,1))
 loss0=np.sum(r**2)
 loss1=np.sum((r-t*other)**2)
 assert loss1<=loss0*(1.+1.e-12)
 return (t*r.mean(0)).astype('<f2'),[t,float(loss0),float(loss1)]
def rms(x):
 return np.sqrt(np.mean(x*x,-1,keepdims=True)+np.float32(1.e-6))
def learn(teacher,student):
 e=(teacher-student)/rms(student)
 e=e.astype('d').reshape(6,T,D)
 a,q=shrink(e[:,0]);b,r=shrink(e[:,1:].mean(1))
 return np.stack((a,b)),[q,r]
def correct(x,bias):
 z=x.reshape(-1,T,D);g=rms(z);v=bias.astype('f')
 z[:,0]+=g[:,0]*v[0];z[:,1:]+=g[:,1:]*v[1]
def run():
 d,meta,floor,budget,c,ss,t,v=features()
 plan=json.load(open('plans12.json'))['models']['G']
 bits=np.array([int(a) for a in plan['mask']])
 gain=ss['G'][:,0]-ss['G'][:,1]
 lst=np.flatnonzero((bits>0)&(c>0))
 lst=lst[np.argsort(gain[lst]/c[lst],kind='stable')]
 removed=[]
 for j in lst:
  if c@bits+EXTRA<=budget:break
  removed.append(int(j));bits[j]=0
 used=int(floor+c@bits)
 assert used+EXTRA<=CAP
 masks=map_mask(bits,meta)
 log={};params=[];history=[]
 def get(k):
  q,a=read(k,masks[k]);log[k]=a
  return q
 z=np.concatenate((np.load('cal7.npy')[:,:-1],np.load('test7.npy')[:8,:-1],np.load('extra.npy')[:8,:-1]))
 x=input_rows(out,z)
 x=np.vstack((x,x[M:]))
 assert x.shape==(M+4096,D)
 for l in range(28):
  now=time.monotonic()
  x=reader11.block(x,l,T,read_tiny(out,l),cfg,get)
  teacher=np.load(A/f'x{l+1}.npy',mmap_mode='r')[:M]
  a,h=learn(teacher,x[:M])
  assert np.isfinite(a).all()
  params.append(a);history.append(h)
  correct(x[:M+2048],a)
  print('CV',l,round(time.monotonic()-now,2),np.round([r[0] for r in h],4),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
 assert sum(i[0] for i in meta['common'].values())+sum(i[0] for i in log.values())==used
 stream=HEADER+np.stack(params).astype('<f2').tobytes()
 assert len(stream)==EXTRA
 Path('delta12.bin').write_bytes(stream)
 y=np.concatenate((np.load('test7.npy')[:8,1:],np.load('extra.npy')[:8,1:])).ravel()
 loss,pred,conf=assess(x[M:].reshape(2,2048,D),y)
 np.savez('cv12.npz',names=['CV','unadjusted'],labels=y,loss=loss,pred=pred,conf=conf)
 detail=dict(unadjusted=used,extra=EXTRA,total=used+EXTRA,removed=removed,history=history,mask=''.join(map(str,bits)),manifest=log,checksum=hashlib.sha256(stream).hexdigest())
 json.dump(detail,open('cv12.json','w'),allow_nan=False,indent=1)
def model_export(dest):
 cv=json.load(open('cv12.json'))
 dest=Path(dest);dest.mkdir(exist_ok=False,parents=True)
 meta=json.load(open('bytes12.json'))
 for name,expected in meta['common'].items():
  shutil.copyfile(out/name,dest/name)
  assert hashlib.file_digest(open(dest/name,'rb'),'sha256').hexdigest()==expected[1]
 masks=map_mask(tuple(map(int,cv['mask'])),meta)
 for k,bits in masks.items():
  h,o,m,streams=packed(k)
  p=dest/(k+'.e8');p.write_bytes(b''.join(serialize(h,streams,bits)))
  assert [p.stat().st_size,hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()]==cv['manifest'][k]
 shutil.copyfile('delta12.bin',dest/'delta12.bin')
 assert sum(p.stat().st_size for p in dest.iterdir())==cv['total']
if __name__=='__main__':
 if len(sys.argv)>1:model_export(sys.argv[1])
 else:run()
