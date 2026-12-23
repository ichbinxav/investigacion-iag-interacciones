import os,sys,struct,json,ctypes as ct, pathlib, time,hashlib
import numpy as np
try: import zipnn_core
except ImportError: zipnn_core=None
import zstandard as zstd
from scipy.special import xlogy
ROOT=pathlib.Path(__file__).parent
lib=ct.CDLL(str(ROOT/'rans.so'))
P=ct.c_void_p; S=ct.c_size_t
lib.enc.argtypes=[P,P,S,P,P,P];lib.enc.restype=S
lib.dec.argtypes=[P,S,P,S,P,P,P,P];lib.dec.restype=ct.c_int
def p(x):return x.ctypes.data
Z=zstd.ZstdCompressor(level=3); D=zstd.ZstdDecompressor()
def z(x):return Z.compress(x)
def frame(b):return struct.pack('<I',len(b))+b
def unframe(b):n=struct.unpack_from('<I',b)[0];return b[4:4+n],b[4+n:]
def hist(e,c,k):return np.bincount(c.astype(np.int32)*256+e,minlength=k*256).reshape(k,256)
def freq(h):
  f=np.zeros(h.shape,dtype=np.uint16)
  for i,v in enumerate(h):
    if not v.sum():f[i,0]=4096;continue
    ix=np.flatnonzero(v); ideal=v[ix]/v.sum()*(4096-len(ix))
    u=np.floor(ideal).astype(int)+1
    u[np.argsort(ideal-np.floor(ideal))[::-1][:4096-u.sum()]]+=1
    f[i,ix]=u
  return f
def entropy(h):
  return float((xlogy(h.sum(1),h.sum(1)).sum()-xlogy(h,h).sum())/np.log(2))
def encode(e,c,h):
  f=freq(h); s=(np.cumsum(f,axis=1)-f).astype(np.uint16)
  out=np.empty(2*e.size+16,np.uint8)
  n=lib.enc(p(e),p(c),e.size,p(f),p(s),p(out))
  assert n>0
  return frame(z(f.tobytes()))+out[:n].tobytes()
def decode(b,c,k):
  t,b=unframe(b); f=np.frombuffer(D.decompress(t),np.uint16).reshape(k,256)
  s=(np.cumsum(f,axis=1)-f).astype(np.uint16)
  lut=np.vstack([np.repeat(np.arange(256,dtype=np.uint8),v.astype(int)) for v in f])
  out=np.empty(c.size,np.uint8); inp=np.frombuffer(b,np.uint8)
  assert lib.dec(p(inp),len(inp),p(c),len(c),p(f),p(s),p(lut),p(out))
  return out
def labels(v,k): # equally populated rank classes, stable ties
  order=np.argsort(v,kind='stable');a=np.empty(v.size,np.uint8);a[order]=np.arange(v.size)*k//v.size;return a
def ctx(r,c,m,n,kr,kc):
  return (r[:,None]*kc+c[None,:]).astype(np.uint8).ravel()
def packlabels(r,c,kr,kc):
  return bytes([kr,kc])+frame(z(r.tobytes()) if kr>1 else b'')+frame(z(c.tobytes()) if kc>1 else b'')
def candidate(e,shape,seed=0):
  if len(shape)<2:return []
  m=shape[0]; n=e.size//m
  if min(m,n)<8:return []
  M=e.reshape(m,n); row=M.mean(1); col=M.mean(0)
  rr={1:np.zeros(m,np.uint8)};cc={1:np.zeros(n,np.uint8)}
  for k in (2,4,8):rr[k]=labels(row,k);cc[k]=labels(col,k)
  candidates=[]
  for kr,kc in [(2,1),(4,1),(8,1),(1,2),(1,4),(1,8),(2,2),(4,2),(2,4),(4,4),(8,4),(4,8)]:
    a=ctx(rr[kr],cc[kc],m,n,kr,kc);h=hist(e,a,kr*kc);head=packlabels(rr[kr],cc[kc],kr,kc)
    score=entropy(h)/8+len(head)+len(z(freq(h).tobytes()))
    candidates.append((score,kr,kc,head,h))
  candidates.sort(key=lambda t:t[0])
  return [(head,ctx(rr[kr],cc[kc],m,n,kr,kc),h,kr,kc) for _,kr,kc,head,h in candidates[:2]]
def split(a,dtype):
  if dtype=='F32':
    v=a.view(np.uint32);e=((v>>23)&255).astype(np.uint8); mant=(v&0x7fffff)|((v>>8)&0x800000)
    rest=np.stack([(mant>>i).astype(np.uint8) for i in [0,8,16]],axis=1).tobytes()
  elif dtype=='BF16':
    v=a.view(np.uint16);e=((v>>7)&255).astype(np.uint8);rest=((v&127)|((v>>8)&128)).astype(np.uint8).tobytes()
  elif dtype=='F16':
    v=a.view(np.uint16);e=((v>>10)&31).astype(np.uint8);mant=(v&1023)|((v>>5)&1024)
    rest=np.packbits(((mant[:,None]>>np.arange(11,dtype=np.uint16))&1).astype(np.uint8),bitorder='little').tobytes()
  else:raise ValueError(dtype)
  return e,rest
def join(e,b,dtype):
  if dtype=='F32':
    t=np.frombuffer(b,np.uint8).reshape(-1,3).astype(np.uint32);v=t[:,0]|t[:,1]<<8|t[:,2]<<16
    return ((v&0x7fffff)|((v&0x800000)<<8)|(e.astype(np.uint32)<<23)).tobytes()
  if dtype=='BF16':
    v=np.frombuffer(b,np.uint8).astype(np.uint16);return ((v&127)|((v&128)<<8)|(e.astype(np.uint16)<<7)).tobytes()
  t=np.unpackbits(np.frombuffer(b,np.uint8),bitorder='little')[:e.size*11].reshape(-1,11)
  v=(t.astype(np.uint16)<<np.arange(11,dtype=np.uint16)).sum(1,dtype=np.uint16)
  return ((v&1023)|((v&1024)<<5)|(e.astype(np.uint16)<<10)).tobytes()
def reader(path,filters=()):
  with open(path,'rb') as f:
    l=struct.unpack('<Q',f.read(8))[0]; meta=json.loads(f.read(l));off=8+l
    for name,v in meta.items():
      if name=='__metadata__':continue
      if filters and not any(k in name for k in filters):continue
      if v['dtype'] not in ['F32','F16','BF16']:continue
      a,b=v['data_offsets'];f.seek(off+a); raw=f.read(b-a);assert len(raw)==b-a
      yield name,v['dtype'],v['shape'],raw
def zipcore(raw,dtype):
  if zipnn_core is None:return None
  groups,br,by=(4,1,220) if dtype=='F32' else (2,int(dtype=='BF16'),10)
  h=bytearray(32);h[:2]=b'ZN';h[16:24]=struct.pack('<Q',len(raw))
  b=zipnn_core.zipnn_core(h,bytes(bytearray(raw)),groups,br,by,0,262144,0.95,10,1)
  out=zipnn_core.combine_dtype(memoryview(b)[32:],groups,br,by,262144,len(raw),1)
  assert bytes(out)==raw
  return len(b)
def test(name,dtype,shape,raw):
  nbytes=4 if dtype=='F32' else 2
  a=np.frombuffer(raw,dtype=np.uint8);e,rest=split(a,dtype);N=e.size
  rc=z(rest); rb=b'\1'+rc if len(rc)<len(rest) else b'\0'+rest
  assert (D.decompress(rb[1:]) if rb[0] else rb[1:])==rest
  zipn=zipcore(raw,dtype);rawz=len(z(raw)); shuffle=len(z(a.reshape(-1,nbytes).T.copy().tobytes()))
  field=len(frame(z(e.tobytes())))+len(rb)
  zero=np.zeros(N,np.uint8);h=hist(e,zero,1);base=encode(e,zero,h)
  assert np.array_equal(decode(base,zero,1),e)
  best=b'\0'+base;chosen=(1,1);H0=entropy(h);H=H0
  start=time.perf_counter()
  for head,c,hh,kr,kc in candidate(e,shape):
    enc=b'\1'+frame(head)+encode(e,c,hh)
    if len(enc)<len(best):best=enc;chosen=(kr,kc);H=entropy(hh)
  if best[0]:
    head,b=unframe(best[1:]);kr,kc=head[:2];r,tail=unframe(head[2:]);cl,tail=unframe(tail);m=shape[0];n=N//m
    r=np.frombuffer(D.decompress(r),np.uint8) if kr>1 else np.zeros(m,np.uint8)
    cl=np.frombuffer(D.decompress(cl),np.uint8) if kc>1 else np.zeros(n,np.uint8)
    recovered=decode(b,ctx(r,cl,m,n,kr,kc),kr*kc)
  else:recovered=decode(best[1:],zero,1)
  assert join(recovered,D.decompress(rb[1:]) if rb[0] else rb[1:],dtype)==raw
  return dict(tensor=name,dtype=dtype,shape=shape,n=N,raw=len(raw),zipnn_core=zipn,zstd=rawz,shuffle=shuffle,field_zstd=field,rans=len(base)+len(rb)+5,proposed=len(best)+len(rb)+4,context=chosen,entropy0=H0,entropy=H,seconds=time.perf_counter()-start)
def main():
  path=sys.argv[1]; out=sys.argv[2];results=[]
  for name,dtype,shape,raw in reader(path,sys.argv[3:]):
    if len(sys.argv)>3 and not any(k in name for k in sys.argv[3:]):continue
    # Limit memory and permit independent blocks; same partition for all codecs.
    if len(shape)>=2 and len(raw)//(4 if dtype=='F32' else 2)>100_000:
      rowbytes=len(raw)//shape[0]; step=max(1,100_000//(rowbytes//(4 if dtype=='F32' else 2)))
      for start in range(0,shape[0],step):
        stop=min(start+step,shape[0]); r=test(name+f'[{start}:{stop}]',dtype,[stop-start,*shape[1:]],raw[start*rowbytes:stop*rowbytes]);results.append(r)
    else:
      r=test(name,dtype,shape,raw);results.append(r)
    print(name,r['context'],r['rans']-r['proposed'],flush=True)
    pathlib.Path(out).write_text(json.dumps(results,indent=2))
  print('TOTAL',len(results),{k:sum(r[k] for r in results) for k in ['n','raw','zstd','shuffle','field_zstd','rans','proposed']},flush=True)
if __name__=='__main__':main()
