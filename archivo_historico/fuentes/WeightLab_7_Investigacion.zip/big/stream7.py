"""One sequential pass over Qwen2.5 1.5B to create two archives, without caching originals."""
from codec import *
import hashlib,sys,resource
root=Path(sys.argv[1]);root.mkdir(exist_ok=True)
src=sys.stdin.buffer;sha=hashlib.sha256()
def read(n):
 b=src.read(n);assert len(b)==n,(n,len(b));sha.update(b);return b
header=json.loads(read(int.from_bytes(read(8),'little')));header.pop('__metadata__',None)
cfg=zlib.compress(Path('config.json').read_bytes(),6);tok=zlib.compress(Path('tokenizer.json').read_bytes(),6)
size=lambda v:int(np.prod(v['shape']))
N=sum(size(v) for v in header.values());V=size(header['model.embed_tokens.weight'])
S=sum(size(v) for v in header.values() if len(v['shape'])==1)
prefix=struct.pack('<4sIIQ',b'QE81',len(cfg),len(tok),N)+cfg+tok
files={};rates={};info={}
for tag,bits,vocab in [('wl7',2.5,2.1),('ref',4,3.98)]:
 f=files[tag]=open(root/(tag+'.e8'),'wb');f.write(prefix)
 body=(bits*N-8*(len(prefix)+2*S+160000)-V*vocab)/(N-S-V)
 rates[tag]=body,vocab
 info[tag]=dict(params=N,body=body,vocabulary=vocab,matrices=[])
print(N,rates,flush=True)
# normalize length on intermediate channels, conditional least squares on vocabulary
def encode(w,rate,center):
 data,_=matrix(w,None,int(w.size*rate/8),center)
 m,d=w.shape;start=4+2*d*(1+int(center))
 mu=np.frombuffer(data,dtype='<f2',count=d,offset=4+2*d).astype('f') if center else 0
 y=recover(data,w.shape)-mu
 E=np.sum(y*y,axis=1).clip(1e-12)
 raw=w-mu
 num=np.sum(y*raw,axis=1)
 gain=(num/E) if center else np.sqrt(np.sum(raw*raw,axis=1)/E)
 # Reuse the FP16 factors
 orig=np.frombuffer(data,dtype='<f2',count=m,offset=start).astype('f')
 a=(orig*gain.clip(.25,2)).clip(1e-7).astype('<f2')
 return data[:start]+a.tobytes()+data[start+m*2:]
def store(k,shape,raw,emb):
 for name,f in files.items():
    b=raw if len(shape)==1 else encode(bf(np.frombuffer(raw,'<u2').reshape(shape)),rates[name][int(emb)],emb)
    meta=json.dumps([k,shape],separators=(',',':')).encode()
    f.write(struct.pack('<HI',len(meta),len(b))+meta+b);info[name]['matrices'].append([k,len(b)])
off=0;t=time.time()
for k,val in sorted(header.items(),key=lambda pair:pair[1]['data_offsets'][0]):
 a,b=val['data_offsets'];assert a==off and val['dtype']=='BF16';shape=val['shape']
 if k=='model.embed_tokens.weight':
    for i in range(0,shape[0],2048):
        sh=[min(2048,shape[0]-i),shape[1]]
        store('emb'+str(i),sh,read(sh[0]*sh[1]*2),True)
        if i%16384==0:print('emb',i,round(time.time()-t),flush=True)
 else:store(k,shape,read(b-a),False)
 if k.endswith('v_proj.weight'):print(k,round(time.time()-t),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
 off=b
assert not src.read(1)
for tag,f in files.items():
 length=f.tell();f.close()
 assert length*8<=(4 if tag=='ref' else 2.5)*N
 with open(f.name,'rb') as g:digest=hashlib.file_digest(g,'sha256').hexdigest()
 info[tag].update(source_sha256=sha.hexdigest(),bytes=length,bpw=length*8/N,sha256=digest)
 json.dump(info[tag],open(tag+'_size.json','w'))
 print(tag,length,8*length/N,digest,sha.hexdigest(),flush=True)
