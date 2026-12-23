from model import *
from codec import Reader
from e8 import matrix,recover,factor
from fetch9 import C
import zlib,hashlib,resource
OUT=Path(os.environ.get("WL9_DIR","/tmp/pre9"))
def frame(b):return struct.pack('<I',len(b))+b
def unframe(b):
 n=struct.unpack_from('<I',b)[0]
 assert n<=len(b)-4
 return b[4:4+n],b[4+n:]
def rpm(v):return float(np.sqrt(np.mean(v*v)))
def ratecurve(importance,average):
 s=np.log2(importance.clip(1e-12));lo=-120.;hi=120.
 for _ in range(60):
    mid=(hi+lo)/2
    if np.clip(mid+s,1.55,5.75).mean()<average:lo=mid
    else:hi=mid
 return np.clip(s+lo,1.55,5.75)
def bands(W,X,goal,maxbytes,tag,l,nb=8):
 d,h=W.shape;w=h//nb
 rms=np.sqrt((X*X).mean(0)).clip(1e-7)
 imp=rms*np.sqrt(sum(np.square(t).sum(0,dtype=np.float64) for t in np.array_split(W,16))/len(W))
 if tag=='pooled':imp*=np.sqrt(.5+.5*np.mean(rms*rms)/(rms*rms))
 if tag in ('plain','iso','shrink'):perm=np.arange(h)
 elif tag=='shuffle':perm=np.random.default_rng(8149+l).permutation(h)
 else:perm=np.argsort(-imp,kind='stable')
 s=np.sqrt(np.mean(imp[perm].reshape(nb,-1)**2,axis=1))
 budget=(maxbytes-2-nb*5-80)*8/W.size
 rates=ratecurve(s,budget) if tag not in ('plain','shuffle','sort','iso','shrink') else np.full(nb,budget)
 R=goal-X@W.T
 sqstart=rpm(R)
 output=bytearray(b'O'+bytes([nb]));pieces=[]
 for j,rate in enumerate(rates):
    jj=perm[w*j:w*(j+1)];x=np.ascontiguousarray(X[:,jj]);u=np.ascontiguousarray(W[:,jj])
    xc=x-x.mean(0)
    target=u
    plan=None if tag=='iso' else factor(xc,2. if tag in ('shrink','pooled') else .12)
    limit=int(rate*u.size/8)
    block,_=matrix(target,plan,limit)
    v=recover(block,u.shape)
    R+=x@(u-v).T
    output+=frame(b'E'+block)
    pieces.append([len(block),round(float(rate),5),rpm(R)])
 assert len(output)<=maxbytes
 return perm,bytes(output),dict(rms_initial=sqstart,bands=pieces,importance=s.tolist())
def raw(m,k):
 a,n,sh=m.parts[k];m.fp.seek(a)
 return m.fp.read(n)
class Backbone(Reader):
 def __init__(self,num):
    if num=='s':super().__init__(os.environ.get('SMALL','/tmp/q6'),'mix')
    elif num=='b':super().__init__(os.environ.get('BIG','/mnt/data/wl7scratch'),'fit')
    elif num=='r':super().__init__(os.environ.get('SMALL','/tmp/q6'),'fb')
    else:raise ValueError(num)
    self.size=self.fp.tell();self.mode=int(num=='s');self.patch={}
    if self.mode:self.u=np.frombuffer(raw(self,'emb0'),'<f2',self.cfg['hidden_size']*4).astype('f').reshape(4,-1)
 def get(self,k):
    if k in self.patch:b=self.patch[k]
    else:b=raw(self,k)
    sh=self.parts[k][-1]
    if len(sh)==1:return bf(np.frombuffer(b,dtype='<u2'))
    if k.startswith('emb') and self.mode:
        if k=='emb0':b=b[8*self.cfg['hidden_size']:]
        a=np.frombuffer(b,'<f2',sh[0]*4).astype('f').reshape(-1,4)
        w=recover(b[sh[0]*8:],sh)
        return w+(a-w@self.u.T)@self.u
    return recover(b,sh)
 def utf(self,data):
    if not data:self.rows=None;return
    rows,p=unframe(data)
    self.rows=np.frombuffer(rows,'<u4')
    assert np.all(self.rows[1:]>self.rows[:-1]) and self.rows[-1]<self.cfg['vocab_size']
    self.extra=recover(p,(len(self.rows),self.cfg['hidden_size']))
 rows=None
 def emb(self,rows):
    z=super().emb(rows)
    if self.rows is not None:
        ids=np.arange(rows.start,rows.start+len(z)) if isinstance(rows,slice) else rows
        j=np.minimum(np.searchsorted(self.rows,ids),len(self.rows)-1)
        ix=(self.rows[j]==ids);z[ix]=self.extra[j[ix]]
    return z
def execdown(data,shape,x):
 d,h=shape;z=np.zeros((len(x),d),'f')
 perm=np.frombuffer(data,'<u2',h)
 assert np.array_equal(np.sort(perm),np.arange(h))
 b=memoryview(data)[2*h:]
 assert b[0]==79
 n=b[1];b=b[2:]
 for ix in perm.reshape(n,-1):
    rawb,b=unframe(b)
    assert rawb[0]==69
    v=recover(rawb[1:],(d,len(ix)))
    z+=x[:,ix]@v.T
 assert len(b)==0
 return z
def pre(m,i,x,L):
 cfg=m.cfg;eps=cfg['rms_norm_eps'];s=f'model.layers.{i}.'
 a=norm(x,m.get(s+'input_layernorm.weight'),eps)
 a=attention(*m.linear(s+'self_attn.',['q_proj','k_proj','v_proj'],a),cfg,len(x)//L,L)
 x+=m.linear(s+'self_attn.',['o_proj'],a)[0]
 a=norm(x,m.get(s+'post_attention_layernorm.weight'),eps)
 gate=m.linear(s+'mlp.',['gate_proj'],a)[0]
 gate*=expit(gate)
 gate*=m.linear(s+'mlp.',['up_proj'],a)[0]
 return gate
def down(i):return f'model.layers.{i}.mlp.down_proj.weight'
def ratio(y,t):return float(((t-y)**2).sum(dtype='d')/(t*t).sum(dtype='d'))
def newutf(num):
 ix=np.load('rows.npy')
 w=Source(os.environ.get('SMALL_HF','../quad/q')).emb(ix) if num=='s' else bf(np.load(C/'utf.npy'))
 body,_=matrix(w,None,int(w.size*(4.45 if num=='s' else 6.5)/8),True)
 patch=frame(ix.astype('<u4').tobytes())+body
 (OUT/(num+'.utf')).write_bytes(patch)
 print('utf',len(patch),flush=True)
def build(num,tag='pooled'):
 t0=time.time();m=Backbone(num);L=129
 if not (OUT/(num+'.utf')).exists():newutf(num)
 m.utf((OUT/(num+'.utf')).read_bytes())
 cal=np.load('cal7.npy');nc=4*L
 x=m.emb(cal.flatten());log=[]
 for i in range(m.cfg['num_hidden_layers']):
    k=down(i);p=OUT/f'{num}{tag}{i}.bin';ck=OUT/f'{num}{tag}.npz'
    if ck.exists() and i<=int(np.load(ck)['i']):
        z=np.load(ck);x=z['x'];log=json.loads(str(z['log']));continue
    g=pre(m,i,x,L)
    _,budget,sh=m.parts[k]
    if num=='s':
        W=Source(os.environ.get('SMALL_HF','../quad/q')).get(k);nb=19;budget-=24000
    else:
        f=C/f'd{i}.raw'
        while not f.exists():time.sleep(1)
        W=bf(np.fromfile(f,'<u2').reshape(sh));nb=20
    Y=g@W.T
    perm,data,r=bands(W,g[:nc],Y[:nc],budget-2*sh[1],tag,i,nb)
    del W
    old=g@m.get(k).T
    p.write_bytes(perm.astype('<u2').tobytes()+data)
    a=execdown(p.read_bytes(),sh,g)
    del g
    x+=a
    r.update(i=i,n=p.stat().st_size,original=m.parts[k][1],max=budget,fit=ratio(a[:nc],Y[:nc]),oldfit=ratio(old[:nc],Y[:nc]),check=ratio(a[nc:],Y[nc:]),old=ratio(old[nc:],Y[nc:]),secs=time.time()-t0,peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    assert r['n']<=budget
    log.append(r)
    print(i,round(r['secs'],2),r['peak'],round(r['old'],6),round(r['check'],6),r['n'],flush=True)
    np.savez(ck.with_suffix('.next.npz'),i=i,x=x,log=json.dumps(log))
    ck.with_suffix('.next.npz').replace(ck)
    if num=='b' and os.environ.get('RELEASE','1')=='1':
        (C/f'{i}.done').touch();f.unlink()
 Path(num+tag+'.json').write_text(json.dumps(log))
if __name__=='__main__':build(*sys.argv[1:])
