from body19 import *
from report19 import win,size,n
from pathlib import Path
import hashlib
dest='/tmp/WeightLab19.bin'
params={'sign':sign.astype('i1'),'branch':int(win),'factor':float(__import__('report19').F[__import__('report19').ix[win]])}
if win==4:
 j=int(np.load('scores19.npz')['winner'])-4
 for l in reversed(range(28)):
  params[str(l)]=j;j=int(np.load(f'learn19_{l}.npz')['parent'+str(j)])
with open(dest,'wb') as out:
 header=json.dumps(params|{'sign':sign.tolist()}).encode()
 out.write(header.ljust(65536,b' '))
 if win==5:np.load('distill19.npy').tofile(out)
 if win==6:basis.astype('f2').tofile(out)
 for l in range(28):
  u=np.load(f'learn19_{l}.npz')
  if win==6:u['decoder'].tofile(out)
  if win==7:u['cancel'].tofile(out)
 def write(w,b):
  if not w.size:return
  y,o=tc(np.ascontiguousarray(w),b)
  assert np.max(abs(unpack(o[:8],b)-y.reshape(-1,128)[:8]))<1e-5
  o.tofile(out)
 for k,(i,a,b,s) in sorted(info.items()):
  if 'layers' not in k and len(s)==2:
   for j in range(19):
    p='H'+str(j) if 'lm_head' in k else ('/tmp/' if j>=13 else '')+'E'+str(j)
    w=bf(np.memmap(p,'<u2','r').reshape(-1,D))
    write(w,3 if win==6 and 'lm_head' in k and j>=17 else 4)
   continue
  l=int(k.split('.')[2]) if 'layers' in k else 27
  if len(s)==1:
   (raw(k,l).view('u4')>>16).astype('u2').tofile(out);continue
  for i in range(0,s[0],2048):
   w=raw(k,l,i,min(i+2048,s[0]))
   if l<4 or 'attn' in k:write(w,4)
   elif 'down_proj' in k:
    idx=np.load(f'learn19_{l}.npz')['rows'+str(i)]
    idx.tofile(out);write(w[idx],4);write(np.delete(w,idx,axis=0),3)
   else:write(w,3)
  print(k,out.tell(),flush=True)
s=os.stat(dest).st_size
assert size(win)==s
print('verified',s,8*s/n,hashlib.file_digest(open(dest,'rb'),'sha256').hexdigest())
