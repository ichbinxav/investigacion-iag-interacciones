from get7 import tmp,off,bf
from orbit import *
def measure(tag,bits,folder,save):
 t=time.perf_counter()
 X=np.load(tmp/'act7.npy',mmap_mode='r')
 d=3584;h=18944;sl=(d,h)
 kt='model.layers.0.'
 offset=off(kt+'mlp.down_proj.weight')[0]-off(kt+'input_layernorm.weight')[0]
 src=tmp/'first.bf16'
 if not src.exists():
    from get7 import get
    src=get('down',*off(kt+'mlp.down_proj.weight'));offset=0
 raw=np.memmap(src,dtype='<u2',offset=offset,shape=sl,mode='r')
 W=np.empty(sl,dtype='f')
 for i in range(0,d,128):W[i:i+128]=bf(raw[i:i+128])
 del raw
 Y=X@W.T;T=len(X)//2
 budget=int(bits*W.size/8)
 header=struct.pack('<4sII',b'QW8A',d,h)
 perm,data,r=bands(W,X[:T],Y[:T],budget-2*h-len(header),tag,0,nb=37)
 del W
 name='first_'+tag+str(bits)
 encoded=header+perm.astype('<u2').tobytes()+data
 assert len(encoded)<=budget
 if save:
    p=tmp/(name+'.bin');p.write_bytes(encoded);encoded=p.read_bytes()
 magic,rows,cols=struct.unpack_from('<4sII',encoded)
 assert (magic,rows,cols)==(b'QW8A',d,h)
 p=np.frombuffer(encoded,'<u2',h,len(header))
 assert np.array_equal(np.sort(p),np.arange(h))
 # Execute on the stream, materializing only one of 37 bands
 stream=encoded[len(header)+2*h:];assert stream[:2]==b'O'+bytes([37])
 stream=stream[2:];Z=np.zeros_like(Y)
 for pp in p.reshape(37,512):
    b,stream=unframe(stream)
    Z+=X[:,pp]@unpack([d,512],b).T
 assert not stream
 e=((Y-Z)**2).reshape(32,-1).sum(1,dtype='d');y=(Y**2).reshape(32,-1).sum(1,dtype='d')
 r.update(tag=tag,bits=bits,params=d*h,bytes=len(encoded),bpw=len(encoded)*8/(d*h),sha256=hashlib.sha256(encoded).hexdigest(),
     SSE=e.tolist(),signal=y.tolist(),cal=e[:16].sum()/y[:16].sum(),test=e[16:].sum()/y[16:].sum(),seconds=time.perf_counter()-t,maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 print(name,r['bpw'],r['cal'],r['test'],r['seconds'],r['maxrss'],flush=True)
 json.dump(r,open(folder/(name+'.json'),'w'))
if __name__=='__main__':
 for m in sys.argv[2:]:measure('plain' if m=='four' else m,4 if m=='four' else 2.5,Path('larger'),m in ('water','local'))
