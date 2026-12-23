from codec import *
path='/tmp/weightlab/pythia.safetensors'
def source():
 with open(path,'rb') as f:
  d=json.loads(f.read(int.from_bytes(f.read(8),'little'))); offset=f.tell()
  for name,v in d.items():
   if not name.endswith(('.weight','.bias')) or v['dtype']!='F16':continue
   sh=v['shape'];a,b=v['data_offsets']
   for i in range(0,sh[0],1024):
    n=min(1024,sh[0]-i);w=sh[1] if len(sh)==2 else 1
    f.seek(offset+a+2*i*w)
    yield name,i,np.frombuffer(f.read(2*n*w),'<f2').reshape((n,*sh[1:]))
NF=np.array([-1,-.6961928,-.5250731,-.3949175,-.2844414,-.1847734,-.09105,0,.07958,.16093,.24611,.337915,.44071,.56262,.72296,1],np.float32)
def quant(x,b):
 g=x.astype('f').reshape(-1,128)
 peak=np.max(abs(g),1);rms=np.maximum(np.sqrt(np.mean(g*g,1)),1e-7)
 if b==5:
  books=NF[None,:];s=peak;ctx=np.zeros(len(g),np.uint8)
 else:
  base={2:[.453,1.51],3:[.245,.756,1.344,2.152],4:[.128,.388,.657,.942,1.256,1.618,2.07,2.73]}[b]
  u=np.array(base);v=u.copy();v[-1]*=1.28
  books=np.array([np.r_[-a[::-1],a] for a in [u,v]],'<f2').astype('f')
  ctx=(peak>3.25*rms).astype(np.uint8);s=rms
 for it in range(1 if b==5 else 3):
  s=np.maximum(s,1e-7).astype('<f2').astype('f')
  q=np.empty(g.shape,np.uint8)
  for j,book in enumerate(books):
   ix=ctx==j;q[ix]=np.searchsorted((book[1:]+book[:-1])/2,g[ix]/s[ix,None])
  if b!=5 and it<2:
   v=books[ctx[:,None],q];s=(g*v).sum(1)/(v*v).sum(1)
 c=np.repeat(ctx,128);e=q.ravel();r=encode(e,c,hist(e,c,len(books)))
 scales=s.astype('<f2').tobytes();sc=min([b'0'+scales,b'1'+z(scales)],key=len)
 payload=frame(sc)+frame(np.packbits(ctx).tobytes() if b!=5 else b'')+frame(books.astype('<f4').tobytes())+r
 assert np.array_equal(unpack(payload,x.shape,b), (books[ctx[:,None],q]*s[:,None]).reshape(x.shape))
 return payload
def unpack(data,shape,b):
 if b>10:
  u,data=unframe(data);a,data=unframe(data)
  u=np.frombuffer(u,'<f4').reshape(-1,512);a=np.frombuffer(a,'<f4').reshape(shape[0],-1)
  v=unpack(data,shape,b-10)
  return v+(a-v@u.T)@u
 if not b:return np.frombuffer(data,'<f2').astype('f').reshape(shape)
 sc,data=unframe(data);labels,data=unframe(data);bk,r=unframe(data)
 s=np.frombuffer(sc[1:] if sc[0]==48 else D.decompress(sc[1:]),'<f2').astype('f')
 ctx=np.unpackbits(np.frombuffer(labels,np.uint8))[:len(s)] if labels else np.zeros(len(s),np.uint8)
 books=np.frombuffer(bk,'<f4').reshape(1 if b==5 else 2,-1)
 e=decode(r,np.repeat(ctx,128),len(books))
 return (books[ctx[:,None],e.reshape(-1,128)]*s[:,None]).reshape(shape)
def build(mode):
 d=[]
 with open(mode+'.bin','wb') as f:
  for name,i,x in source():
   emb='embed' in name
   b={'hybrid':(5 if i<14336 else 2) if emb else 5,'blend':(5 if i<8192 else 3 if i<23552 else 2) if emb else 5,'focus':(4 if i<15360 else 2) if emb else 4,'tier':(4 if i<8192 else 3 if i<24576 else 2) if emb else 4,'wide':(4 if i<4096 else 3 if i<37888 else 2) if emb else 4,'nf':5,'four':4,'three':3,'mix':(3 if i<16384 else 2) if emb else 4,'front':(4 if i<8192 else 2) if emb else 4,'input':(3 if 'embed_in' in name else 2) if emb else 4}[mode.removeprefix('p')] if x.ndim==2 else 0
   key=f'cache/{name}-{i}-{b}'
   if not os.path.exists(key):open(key,'wb').write(quant(x,b) if b else x.tobytes())
   data=open(key,'rb').read()
   if mode.startswith('p') and name=='embed_out.weight':
    u=np.load('basis.npy')[-1:].copy();a=x.astype('f')@u.T
    key2=key+'-pc'
    if not os.path.exists(key2):open(key2,'wb').write(quant(x.astype('f')-a@u,b))
    data=frame(u.tobytes())+frame(a.tobytes())+open(key2,'rb').read();b+=10
   d.append([name,i,x.shape,b,f.tell(),len(data)]);f.write(data)
  index=z(json.dumps(d).encode());f.write(index+struct.pack('<I',len(index)))
  print(mode,f.tell(),8*f.tell()/70426624,flush=True)
if __name__=='__main__':
 os.makedirs('cache',exist_ok=True)
 for m in sys.argv[1:]:build(m)
