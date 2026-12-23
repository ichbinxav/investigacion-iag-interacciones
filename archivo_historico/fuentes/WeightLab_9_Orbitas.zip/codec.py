"""E8 weights with optional conditional feedback. Little endian format."""
import os
os.environ['OPENBLAS_NUM_THREADS']=os.getenv('BLAS9','1')
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from scipy.linalg import cholesky,solve_triangular
from model import Source,bf,forward,evaluate
from pathlib import Path
import struct,json,os,sys,time,zlib
import lattice,entropy as rans
def factor(x,damp=.02):
    # H=U U' where U is upper triangular. Each causal block uses earlier errors.
    H=(x.T@x)/len(x)
    s=np.diag(H).copy()
    H.flat[::len(H)+1]+=damp*np.mean(s)
    U=cholesky(H[::-1,::-1],lower=True,check_finite=False)[::-1,::-1].copy()
    del H
    d=len(U)
    diag=np.stack([U[i:i+8,i:i+8] for i in range(0,d,8)])
    imp=np.sqrt((diag*diag).sum(-1)).reshape(-1)
    scale=np.clip(imp/np.median(imp),.10,10).astype('f2').astype('f')
    U/=scale[:,None]
    diag/=scale.reshape(-1,8,1)
    inv=np.linalg.inv(diag)
    # F=U times inverse of its block diagonal. Only upper triangle needed.
    F=U # overwrite one disjoint column stripe at a time
    plans=[]
    for i in range(0,d,128):
        b=min(128,d-i);sl=slice(i,i+b)
        piece=U[:i+b,sl].reshape(i+b,-1,8).transpose(1,0,2)
        F[:i+b,sl]=(piece@inv[i//8:(i+b)//8]).transpose(1,0,2).reshape(i+b,b)
        f=F[sl,sl].copy()
        for k in range(0,b,8):f[k:k+8,k:k+8]=np.eye(8)
        T=np.eye(b,dtype='f')-solve_triangular(f,np.eye(b,dtype='f'),lower=False,unit_diagonal=True,check_finite=False)
        plans.append((i,sl,T))
    return scale,F,plans
def points(x,plan):
    if plan is None:return lattice.quant(x)
    scale,F,plans=plan
    e=np.empty_like(x)
    sym=np.empty(x.shape,'i2');y=np.empty_like(x)
    for i,sl,T in plans:
        a=x[:,sl].copy()
        if i:
            ext=e[:,:i]@F[:i,sl]
            a+=ext-ext@T
        y[:,sl],sym[:,sl]=lattice.feedback(a,T)
        e[:,sl]=x[:,sl]-y[:,sl]
    return y,sym
def matrix(w,plan,limit,center=False):
    m,d=w.shape
    scale=plan[0] if plan else np.ones(d,'f')
    mu=w.mean(0).astype('<f2').astype('f') if center else np.zeros(d,'f')
    base=(w-mu)*scale
    rms=np.sqrt((base*base).mean(1,keepdims=True)).clip(1.e-7)
    # Entropy pilot; budget verified by serialization, independent of approximation.
    pay=limit-2*(m+d*(1+int(center)))-4
    target=8*pay/w.size
    g=2**(target-2.057)
    sample=base[::max(1,m//128)]/rms[::max(1,m//128)]
    for j in range(2):
        sy=lattice.quant(sample*g)[1]
        cnt=np.bincount(sy.reshape(-1).astype('i')+32768)
        prob=cnt[cnt>0]/sy.size
        ent=-(prob*np.log2(prob)).sum()
        g*=2**(target-ent-.025)
    prefix=struct.pack('<I',int(center))+scale.astype('<f2').tobytes()+(mu.astype('<f2').tobytes() if center else b'')
    for it in range(10):
        row=(rms/g).clip(1.e-7).astype('<f2')
        y,sym=points(base/row.astype('f'),plan)
        raw=rans.encode(sym.reshape(-1,1))
        if len(raw)<=pay:
            assert np.array_equal(sym,rans.decode(raw).reshape(m,d))
            assert np.array_equal(y,lattice.decode(sym))
            break
        g*=2**(target-8*len(raw)/w.size-.025)
    else: raise ValueError('rate infeasible')
    return prefix+row.tobytes()+raw,it
def recover(data,shape):
    m,d=shape
    cent=struct.unpack_from('<I',data)[0]
    assert cent in (0,1)
    end=(cent+1)*d+m
    coeff=np.frombuffer(data,'<f2',end,4).astype('f')
    scale=coeff[:d]
    mu=coeff[d:2*d] if cent else 0
    row=coeff[-m:]
    sym=rans.decode(memoryview(data)[4+2*end:],max_elements=m*d).reshape(shape)
    return lattice.decode(sym)*row[:,None]/scale+mu

class Writer(Source):
    def __init__(self,m,tag):
        super().__init__(m)
        self.tag=tag;self.seen=set()
        cfg=zlib.compress(Path(m+'/config.json').read_bytes(),6)
        tok=zlib.compress(Path(m+'/tokenizer.json').read_bytes(),6)
        self.file=open(m+'/'+tag+'.e8','wb')
        self.file.write(struct.pack('<4sIIQ',b'QE81',len(cfg),len(tok),self.params)+cfg+tok)
        self.nm=sum(int(np.prod(s)) for p,o,s in self.parts.values() if len(s)==2)
        # 2048 rows per embedding part, others complete.
        n=1+self.cfg['vocab_size']//2048+len(self.parts)
        room=int(self.params*2.5/8)-self.file.tell()-n*180-(self.params-self.nm)*2
        self.bpw=8*room/self.nm
        self.stat=[]
        print('target matrices',self.bpw,'fixed',self.file.tell(),flush=True)
    def write(self,k,a,b):
        meta=json.dumps([k,a],separators=(',',':')).encode()
        assert len(meta)+6<=180
        self.file.write(struct.pack('<HI',len(meta),len(b))+meta+b)
    def store(self,k,w,plan=None,center=False):
        data,j=matrix(w,plan,int(w.size*self.bpw/8),center)
        self.write(k,w.shape,data)
        self.stat.append([k,len(data),j])
    def get(self,k):
        if k not in self.seen and len(self.parts[k][2])==1:
            self.write(k,self.parts[k][2],self.raw(k).tobytes());self.seen.add(k)
        return super().get(k)
    def linear(self,scope,keys,x):
        plan=factor(x) if x.shape[1]<=2048 and self.tag in ('fb','wl4') else None
        for key in keys:
            k=scope+key+'.weight'
            self.store(k,self.get(k),plan)
            self.seen.add(k)
        del plan
        return super().linear(scope,keys,x)
    def encode(self):
        t=time.time()
        forward(self,np.load(self.m+'/cal.npy')[:4])
        assert set(self.parts)-self.seen=={'model.embed_tokens.weight'}
        print('body',time.time()-t,'retries',sum(x[2] for x in self.stat),flush=True)
        for i in range(0,self.cfg['vocab_size'],2048):
            self.store('emb'+str(i),self.emb(slice(i,i+2048)),center=True)
        length=self.file.tell()
        self.file.close()
        assert length*8<=2.5*self.params
        log=dict(params=self.params,bytes=length,bpw=8*length/self.params,elapsed=time.time()-t)
        print(log,flush=True)
        json.dump(dict(**log,matrices=self.stat),open(self.m+'/'+self.tag+'_counts.json','w'))
class Reader(Source):
    def __init__(self,m,tag):
        self.m=m;self.parts={};self.fp=open(m+'/'+tag+'.e8','rb')
        f=self.fp
        magic,a,b,self.params=struct.unpack('<4sIIQ',f.read(20));assert magic==b'QE81'
        self.cfg=json.loads(zlib.decompress(f.read(a)))
        self.tokenizer=zlib.decompress(f.read(b))
        while True:
            z=f.read(6)
            if not z:break
            n,j=struct.unpack('<HI',z)
            k,s=json.loads(f.read(n))
            self.parts[k]=(f.tell(),j,tuple(s))
            f.seek(j,1)
        assert f.tell()==os.fstat(f.fileno()).st_size and self.params==sum(int(np.prod(a[2])) for a in self.parts.values())
    def get(self,k):
        off,n,shape=self.parts[k]
        self.fp.seek(off)
        b=self.fp.read(n)
        if len(shape)==1:return bf(np.frombuffer(b,dtype='<u2'))
        return recover(b,shape)
    def emb(self,rows):
        if isinstance(rows,slice):
            a=rows.start; start=a//2048*2048
            assert rows.stop<=start+2048
            return self.get('emb'+str(start))[a-start:rows.stop-start]
        out=np.empty((len(rows),self.cfg['hidden_size']),'f')
        for s in np.unique(rows//2048*2048):
            ids=np.where((rows>=s)&(rows<s+2048))
            out[ids]=self.get('emb'+str(s))[rows[ids]-s]
        return out
if __name__=='__main__':
    m,tag=sys.argv[1:3]
    if 'make' in sys.argv:Writer(m,tag).encode()
    if 'test' in sys.argv:evaluate(Reader(m,tag),tag,'test')
