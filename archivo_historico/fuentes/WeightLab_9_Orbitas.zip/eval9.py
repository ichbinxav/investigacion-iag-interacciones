from lab import *
from scipy.special import expit
def config(num,choice):
 tag='pooled'
 m=Backbone(num)
 utf=b''
 if choice.endswith('utf'):
    utf=(OUT/(num+'.utf')).read_bytes()
    choice=choice[:-3]
 if choice in ('pool','pick'):
    log=json.loads(Path(num+tag+'.json').read_text())
    for r in log:
        if choice=='pick' and r['check']>=r['old']:continue
        i=r['i']
        m.patch[down(i)]=OUT/f'{num}{tag}{i}.bin'
 elif choice not in ('base',''):raise ValueError(choice)
 m.utf(utf);m.utfdata=utf
 return m
def getdown(m,k):
 v=m.patch.get(k)
 if v is None:return m.get(k)
 if isinstance(v,Path):return v.read_bytes()
 if isinstance(v,bytes):return v
 return raw(m,k)
def serial(m):
 keys=[k for k in m.parts if k in m.patch]
 m.fp.seek(0)
 magic,a,b,n=struct.unpack('<4sIIQ',m.fp.read(20));assert magic==b'QE81'
 yield struct.pack('<4sBIIQ',b'QO91',m.mode,a,b,n)
 yield m.fp.read(a+b)
 yield frame(m.utfdata)
 for k,(o,j,sh) in m.parts.items():
    data=getdown(m,k) if k in keys else raw(m,k)
    if m.mode==3 and k.startswith('emb'):
        a=(8*sh[1] if k=='emb0' else 0)+8*sh[0]+4
        constant=np.ones(sh[1],dtype='<f2').tobytes()
        assert data[a:a+len(constant)]==constant
        data=data[:a]+data[a+len(constant):]
    st=json.dumps([k,sh],separators=(',',':')).encode()
    yield struct.pack('<BHI',int(k in keys),len(st),len(data))+st
    yield data
class Portable(Backbone):
 def __init__(self,file):
    f=self.fp=open(file,'rb');self.parts={};self.patch={}
    magic,self.mode,a,b,self.params=struct.unpack('<4sBIIQ',f.read(21));assert magic==b'QO91'
    self.cfg=json.loads(zlib.decompress(f.read(a)));self.tokenizer=zlib.decompress(f.read(b))
    self.utfdata=f.read(struct.unpack('<I',f.read(4))[0]);self.utf(self.utfdata)
    while True:
        t=f.read(7)
        if not t:break
        y,n,j=struct.unpack('<BHI',t)
        k,s=json.loads(f.read(n))
        assert k not in self.parts
        self.parts[k]=(f.tell(),j,tuple(s))
        if y:self.patch[k]=True
        f.seek(j,1)
    self.size=f.tell()
    assert self.size==os.stat(file).st_size and self.params==sum(int(np.prod(sh)) for _,_,sh in self.parts.values())
    if self.mode:self.u=np.frombuffer(raw(self,'emb0'),'<f2',self.cfg['hidden_size']*4).astype('f').reshape(4,-1)
 def get(self,k):
    if self.mode!=3 or not k.startswith('emb'):return super().get(k)
    sh=self.parts[k][-1];data=raw(self,k)
    if k=='emb0':data=data[8*self.cfg['hidden_size']:]
    a=np.frombuffer(data,'<f2',sh[0]*4).astype('f').reshape(-1,4)
    z=data[8*sh[0]:]
    w=recover(z[:4]+np.ones(sh[1],dtype='<f2').tobytes()+z[4:],sh)
    return w+(a-w@self.u.T)@self.u
 def linear(self,scope,keys,x):
    if keys==['down_proj'] and scope+'down_proj.weight' in self.patch:
        k=scope+'down_proj.weight'
        return [execdown(raw(self,k),self.parts[k][-1],x)]
    return super().linear(scope,keys,x)
def size(m,path=None):
 h=hashlib.sha256();n=0
 if path:f=open(path,'wb')
 for a in serial(m):
    h.update(a);n+=len(a)
    if path:f.write(a)
 if path:f.close()
 return dict(bytes=n,bpw=8*n/m.params,sha256=h.hexdigest(),params=m.params,layers=[int(k.split('.')[2]) for k in m.patch],utf=len(m.utfdata))
def layer(m,i,x,L,chunk):
 cfg=m.cfg;eps=cfg['rms_norm_eps'];s=f'model.layers.{i}.'
 a=norm(x,m.get(s+'input_layernorm.weight'),eps)
 a=attention(*m.linear(s+'self_attn.',['q_proj','k_proj','v_proj'],a),cfg,len(x)//L,L)
 x+=m.linear(s+'self_attn.',['o_proj'],a)[0]
 del a
 a=norm(x,m.get(s+'post_attention_layernorm.weight'),eps)
 gate=m.get(s+'mlp.gate_proj.weight')
 up=m.get(s+'mlp.up_proj.weight')
 k=down(i);A=getdown(m,k)
 for j in range(0,len(x),chunk):
    y=a[j:j+chunk];g=y@gate.T
    g*=expit(g)
    g*=y@up.T
    x[j:j+chunk]+=execdown(A,m.parts[k][-1],g) if isinstance(A,bytes) else g@A.T
    del g
def run(num,choice,split='both',device=None):
 t=time.monotonic();m=config(num,choice) if not device else Portable(device)
 tag=num+'_'+choice+'_'+split
 if device:info=dict(bytes=m.size,bpw=8*m.size/m.params)
 else:info=size(m)
 print(tag,info,flush=True)
 sets={}
 if split in ('test','both'):sets['wiki']=np.load('test7.npy' if num=='b' else 'test.npy')
 if split in ('ud','both'):sets['ud']=np.load('ud9.npy')
 if split.endswith('.npy'):sets['extra']=np.load(split)
 assert sets
 for name,tokens in sets.items():
    start=time.monotonic()
    x=m.emb(tokens.ravel())
    L=tokens.shape[1]
    for i in range(m.cfg['num_hidden_layers']):
        layer(m,i,x,L,640 if num=='b' else 1024)
        if i%4==3:print(i+1,round(time.monotonic()-start,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    hh=norm(x,m.get('model.norm.weight'),m.cfg['rms_norm_eps']);del x
    r=metrics(m,tokens,hh)
    r.update(seconds=time.monotonic()-start,peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(tag,name,r['ppl'],r['acc'],r['seconds'],flush=True)
    info[name]=r;del hh
    Path(tag+'.json').write_text(json.dumps(info))
if __name__=='__main__':run(*sys.argv[1:])
