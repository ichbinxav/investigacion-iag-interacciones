from body20 import *
from report20 import win,size,n
from head20 import candidate
import hashlib,sys
# Optionally retain the binary using a user-supplied path. Default stream is hash-only.
dest=open(sys.argv[1],'xb') if len(sys.argv)>1 else None
digest=hashlib.sha256();length=0
def emit(o):
 global length
 data=memoryview(np.ascontiguousarray(o)).cast('B') if not isinstance(o,bytes) else o
 digest.update(data);length+=len(data)
 if dest:dest.write(data)
def logcode(s):
 return np.rint(np.log2(s)*64).astype('i1')
def write(w,b):
 if not w.size:return
 y,o=enc(np.ascontiguousarray(w),b,1.35)
 assert np.max(abs(decode(o[:4],b,1.35)-y.reshape(-1,128)[:4]))<1e-5
 emit(o)
counts={}
if win==1:
 for l in range(4,28):
  u=np.load(f'rows20_{l}.npz');counts[l]=[len(u['old'+str(i)]) for i in range(0,D,1024)]
params={'sign':sign.tolist(),'branch':int(win),'counts':counts,'lut3':table(3,1.35).tolist(),'lut4':table(4,1.35).tolist()}
from report20 import F,ix
params['temperature_multiplier']=float(F[ix[win]])
emit(json.dumps(params).encode().ljust(65536,b' '))
if win>=2:
 for l in range(28):
  st=np.load(f'stat20_{l}.npz')
  for name in ['qkv','o','mlp','down']:emit(logcode(scale(st[name])))
if win>=3:
 sh=np.load('heads20.npz')['short' if win==3 else 'full'];emit(logcode(sh))
if win==5:emit(np.load('gains20.npy'))
if win==6:
 codes=np.load('scores20.npz')['choice']
 emit((codes.reshape(-1,4)@np.array([1,4,16,64],dtype='u1')).astype('u1'))
for k,(i,a,b,s) in sorted(info.items()):
 if 'layers' not in k and len(s)==2:
  for j in range(19):
   p='H'+str(j) if 'lm_head' in k else ('/tmp/' if j>=13 else '')+'E'+str(j)
   w=bf(np.memmap(p,'<u2','r').reshape(-1,D))
   if win>=3 and 'lm_head' in k:
    w*=sh
    if win==6:w/=np.array([1,.91,1.1],'f')[codes[j*8192:j*8192+len(w)],None]
   write(w,4)
  continue
 l=int(k.split('.')[2]) if 'layers' in k else 27
 if len(s)==1:
  emit((raw(k,l).view('u4')>>16).astype('u2'));continue
 st=np.load(f'stat20_{l}.npz')
 label='down' if 'down_proj' in k else 'mlp' if 'mlp' in k else 'o' if 'o_proj' in k else 'qkv'
 for i in range(0,s[0],1024):
  w=raw(k,l,i,min(i+1024,s[0]))
  if win>=2:w*=scale(st[label])
  if l<4 or 'attn' in k:write(w,4)
  elif 'down_proj' in k:
   ids=np.load(f'rows20_{l}.npz')[('old' if win==1 else 'new')+str(i)]
   emit(ids);write(w[ids],4);write(np.delete(w,ids,axis=0),3)
  else:write(w,3)
 print(k,length,flush=True)
if dest:dest.close()
assert size(win)==length
print('verified',length,8*length/n,digest.hexdigest())
