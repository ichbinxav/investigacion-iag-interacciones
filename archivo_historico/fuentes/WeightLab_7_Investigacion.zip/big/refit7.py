"""One layer of public BF16 weights at a time in execution order.
Use unmodified BF16 weights in the teacher and only validation rows to encode."""
from codec import *
from model import metrics
from score7 import sample
from range7 import fetch,hdr,offsets,bounds,names
from concurrent.futures import ThreadPoolExecutor
from tokenizers import Tokenizer
import hashlib,resource
root=Path(sys.argv[1]);cache=root/'cache';cache.mkdir(parents=True,exist_ok=True)
t0=time.time()
def get_cal():
 if not Path('cal7.npy').exists():
    s=Path('corpus/wikitext-validation.txt').read_text()
    assert hashlib.sha256(s.encode()).hexdigest()=='b44fb967f92b525731216a507d1fbc44b97446b7ef0a2b4d1a893f81f1bbc29e'
    v=Tokenizer.from_file('tokenizer.json').encode(s[:150000],add_special_tokens=False).ids
    np.save('cal7.npy',np.array([v[j:j+129] for j in np.linspace(300,len(v)-129,6,dtype=int)],dtype=np.int32))
 return np.load('cal7.npy')
C=get_cal();T=sample();nc=C.size
def hfile(path):
 with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
N=sum(int(np.prod(v['shape'])) for v in hdr.values());V=int(np.prod(hdr['model.embed_tokens.weight']['shape']))
S=sum(int(np.prod(v['shape'])) for v in hdr.values() if len(v['shape'])==1)
cfg=zlib.compress(Path('config.json').read_bytes(),6);tok=zlib.compress(Path('tokenizer.json').read_bytes(),6)
prefix=struct.pack('<4sIIQ',b'QE81',len(cfg),len(tok),N)+cfg+tok
vr=2.26;br=(2.5*N-8*(len(prefix)+2*S+160000)-V*vr)/(N-S-V)
log=dict(params=N,body=br,vocabulary=vr,matrices=[])
class Layer(Source):
 def __init__(self):
    self.cfg=json.loads(zlib.decompress(cfg));self.params=N;self.parts=hdr
    self.ep=fetch(cache,-1)
    self.done=set();self.current=-1;self.start=0
    state=cache/'progress.npz'
    if state.exists():
        a=np.load(state,allow_pickle=False);self.start=int(a['start']);self.resume_x=a['x']
        log['matrices']=json.loads(str(a['matrices']));self.done={k for k,_ in log['matrices']}
        if self.start>9:self.final=a['final']
        self.current=self.start-1
    if self.start:
        self.f=open(root/'fit.e8','r+b');self.f.seek(int(a['pos']));self.f.truncate();a.close()
    else:self.f=open(root/'fit.e8','wb');self.f.write(prefix)
    self.pool=ThreadPoolExecutor(2)
    self.queue={i:self.pool.submit(fetch,cache,i) for i in range(self.start,min(28,self.start+2))}
 def checkpoint(self,i,x):
    self.f.flush()
    np.savez(cache/'next.npz',start=i+1,x=x,matrices=json.dumps(log['matrices']),pos=self.f.tell(),final=getattr(self,'final',np.zeros(1)))
    (cache/'next.npz').replace(cache/'progress.npz')
    if self.path.is_file():self.path.unlink()
 def raw(self,k):
    if k=='model.embed_tokens.weight':p=self.ep;l=-1
    else:
        l=9 if k=='model.norm.weight' else int(k.split('.')[2])
        if l!=self.current:
            if l==9 and self.current==27:
                return self.final
            assert l==self.current+1
            if hasattr(self,'path') and self.path.is_file():self.path.unlink()
            self.path=self.queue.pop(l).result();self.current=l
            if l+2<28:self.queue[l+2]=self.pool.submit(fetch,cache,l+2)
            if l==9:self.final=self.raw('model.norm.weight').copy()
        p=self.path
    return np.memmap(p,offset=offsets(k)[0]-bounds(l)[0],dtype='<u2',mode='r',shape=tuple(hdr[k]['shape']))
 def write(self,k,sh,b):
    meta=json.dumps([k,sh],separators=(',',':')).encode()
    self.f.write(struct.pack('<HI',len(meta),len(b))+meta+b);log['matrices'].append([k,len(b)])
 def get(self,k):
    raw=self.raw(k)
    if raw.ndim==1 and k not in self.done:
        self.write(k,raw.shape,raw.tobytes());self.done.add(k)
    return bf(raw)
 def linear(self,scope,keys,x):
    cal=x[:nc]
    plan=factor(cal,.055) if x.shape[1]<=1536 else None
    if not plan:
        rms=np.sqrt(np.mean(cal*cal,axis=0)).clip(1e-8)
        scale=np.clip((rms/np.median(rms))**.45,.25,5).astype('<f2')
    outputs=[]
    for key in keys:
        k=scope+key;w=self.get(k+'.weight');y=x@w.T
        b,_=matrix(w if plan else w*scale.astype('f'),plan,int(br*w.size/8))
        if not plan:b=b[:4]+scale.tobytes()+b[4+2*len(scale):]
        self.write(k+'.weight',w.shape,b);self.done.add(k+'.weight')
        if k+'.bias' in self.parts:y+=self.get(k+'.bias')
        outputs.append(y)
    return outputs
 def finish(self,h):
    assert set(hdr)-self.done=={'model.embed_tokens.weight'}
    plan=factor(h[:nc],.22)
    for i in range(0,self.cfg['vocab_size'],2048):
        x=self.emb(slice(i,i+2048))
        b,_=matrix(x,plan,int(x.size*vr/8),center=True)
        self.write('emb'+str(i),x.shape,b)
    self.f.close();self.pool.shutdown()
    sz=os.stat(self.f.name).st_size;assert sz*8<=2.5*N
    log.update(sha256=hfile(self.f.name),bytes=sz,bpw=sz*8/N,wall=time.time()-t0,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    json.dump(log,open('fit_size.json','w'))
    print({k:v for k,v in log.items() if k!='matrices'},flush=True)
m=Layer()
from smallbatch import batched
h=batched(m,C,T,cache)
r=metrics(m,T,h[nc:]);r.update(tag='bf16',seconds_including_fit=time.time()-t0)
json.dump(r,open('bf16_score.json','w'));print('teacher',r['ppl'],r['acc'],flush=True)
m.finish(h)
