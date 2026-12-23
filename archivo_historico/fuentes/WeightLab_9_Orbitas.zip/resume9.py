"""WeightLab 9 - Qwen2.5 1.5B. Recuperación independiente sobre el código de la ronda 7.
Ejecutar en big/ junto a fit.e8, cal7.npy, test7.npy y ref_score.json.
Requiere Python 3.11+, NumPy, SciPy, tokenizers, curl y g++ AVX2.
Usar un directorio diferente si se modifica cualquier ajuste.
"""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[v]='1'
import json,struct,hashlib,subprocess,sys,zlib,io
from pathlib import Path
import numpy as np
from scipy.special import expit
from tokenizers import Tokenizer
from codec import Reader, matrix, factor, recover
from model import Source, attention, norm, metrics, bf
from range7 import URL, offsets
ROOT=Path(os.environ.get('ORBIT_TMP','resume9'))
ROOT.mkdir(exist_ok=True,parents=True)
F=Path('fit.e8')
def sha(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
if sha(F)!='aecf7cfbceb0e425818727e5b117e06a8fb78f9dd7203d6c4c3914327ff728c6':
    raise ValueError('fit.e8 incorrecto')
BASE=Reader('.','fit')
D,H=1536,8960
assert BASE.params==1543714304
def frame(b):
    return struct.pack('<I',len(b))+b
def readframe(f):
    n,=struct.unpack('<I',f.read(4))
    b=f.read(n)
    if len(b)!=n: raise EOFError
    return b
def atomic(p,b):
    q=p.with_suffix(p.suffix+'.tmp')
    q.write_bytes(b)
    q.replace(p)
def save(p,**data):
    b=io.BytesIO()
    np.savez(b,**data)
    atomic(p,b.getvalue())
def down(i):
    return f'model.layers.{i}.mlp.down_proj.weight'
def request(a,b):
    return subprocess.Popen(['curl','-fsSL','--max-time','360',
        '--range',f'{a}-{b-1}',URL],stdout=subprocess.PIPE)
def original(i):
    a,b=offsets(down(i))
    assert b-a==D*H*2
    with request(a,b) as job:
        data=job.stdout.read(b-a)
        if len(data)!=b-a or job.stdout.read(1) or job.wait():
            raise OSError('Rango BF16 incompleto')
    return bf(np.frombuffer(data,'<u2').reshape(D,H)),hashlib.sha256(data).hexdigest()
def incomplete(tok):
    b=[*range(33,127),*range(161,173),*range(174,256)]
    c=b.copy()
    for i in range(256):
        if i not in b:
            c.append(256+len(b)-188)
            b.append(i)
    tab=dict(zip(map(chr,c),b))
    out=[]
    for i in range(BASE.cfg['vocab_size']):
        t=tok.id_to_token(i)
        if not t or any(x not in tab for x in t): continue
        v=bytes(tab[x] for x in t)
        keep=128<=v[0]<=191
        for j in range(1,min(4,len(v))+1):
            a=v[-j]
            if 128<=a<=191: continue
            n=2 if 194<=a<=223 else 3 if 224<=a<=239 else 4 if 240<=a<=244 else 1
            keep=keep or n>j
            break
        if keep: out.append(i)
    assert len(out)==1435
    return np.array(out,'<u4')
def utf():
    f=ROOT/'utf.bin'
    if f.exists():return f.read_bytes()
    ids=incomplete(Tokenizer.from_str(BASE.tokenizer.decode()))
    a,b=offsets('model.embed_tokens.weight')
    keep=[]
    digest=hashlib.sha256()
    V=BASE.cfg['vocab_size']
    with request(a,b) as job:
        for i in range(0,V,512):
            n=min(512,V-i)
            z=job.stdout.read(n*D*2)
            if len(z)!=n*D*2:raise EOFError
            digest.update(z)
            idx=ids[(ids>=i)&(ids<i+n)]-i
            keep.append(np.frombuffer(z,'<u2').reshape(n,D)[idx])
        if job.stdout.read(1) or job.wait():raise OSError('vocabulario')
    assert digest.hexdigest()=='e3bc56eb7aa8874318fd222e990d5b65e53d97a7880cafd181dcc805f29d2f90'
    W=bf(np.concatenate(keep))
    data=frame(ids.tobytes())+matrix(W,None,int(W.size*6.5/8),True)[0]
    atomic(f,data)
    return data
def setutf(m,v):
    m.ids=None
    if not v:return
    f=io.BytesIO(v)
    m.ids=np.frombuffer(readframe(f),'<u4')
    assert len(m.ids)==1435 and np.all(m.ids[1:]>m.ids[:-1])
    m.extra=recover(f.read(),(len(m.ids),D))
class Model(Reader):
    def __init__(self,path=None):
        self.bands=set()
        if path is None:
            super().__init__('.','fit')
            setutf(self,utf())
            return
        f=self.fp=open(path,'rb')
        magic,mode,a,b,self.params=struct.unpack('<4sBIIQ',f.read(21))
        assert (magic,mode,self.params)==(b'QO91',0,BASE.params)
        self.cfg=json.loads(zlib.decompress(f.read(a)))
        self.tokenizer=zlib.decompress(f.read(b))
        setutf(self,readframe(f))
        self.parts={}
        while True:
            x=f.read(7)
            if not x:break
            y,n,j=struct.unpack('<BHI',x)
            k,s=json.loads(f.read(n))
            assert k not in self.parts and tuple(s)==BASE.parts[k][-1]
            self.parts[k]=(f.tell(),j,tuple(s))
            if y:self.bands.add(k)
            f.seek(j,1)
        assert f.tell()==path.stat().st_size and self.parts.keys()==BASE.parts.keys()
    def emb(self,rows):
        z=super().emb(rows)
        if self.ids is None:return z
        ids=np.arange(rows.start,rows.start+len(z)) if isinstance(rows,slice) else rows
        j=np.minimum(np.searchsorted(self.ids,ids),len(self.ids)-1)
        ix=self.ids[j]==ids
        z[ix]=self.extra[j[ix]]
        return z
    def output(self,i,g):
        k=down(i)
        if k not in self.bands:return g@self.get(k).T
        o,n,_=self.parts[k]
        self.fp.seek(o)
        return apply(self.fp.read(n),g)
def pre(m,i,x,L):
    s=f'model.layers.{i}.'
    eps=m.cfg['rms_norm_eps']
    u=norm(x,m.get(s+'input_layernorm.weight'),eps)
    q=m.linear(s+'self_attn.',['q_proj','k_proj','v_proj'],u)
    a=attention(*q,m.cfg,len(x)//L,L)
    x+=m.linear(s+'self_attn.',['o_proj'],a)[0]
    u=norm(x,m.get(s+'post_attention_layernorm.weight'),eps)
    g=m.linear(s+'mlp.',['gate_proj'],u)[0]
    g*=expit(g)
    g*=m.linear(s+'mlp.',['up_proj'],u)[0]
    return g
def encode(W,X,limit):
    r=np.sqrt((X*X).mean(0)).clip(1e-7)
    power=sum((w*w).sum(0,dtype=np.float64) for w in np.array_split(W,16))
    imp=r*np.sqrt(power/D)
    imp*=np.sqrt(.5+.5*np.mean(r*r)/(r*r))
    perm=np.argsort(-imp,kind='stable')
    b=np.log2(np.sqrt((imp[perm].reshape(20,-1)**2).mean(1)).clip(1e-12))
    avg=(limit-2*H-2-20*5-80)*8/W.size
    lo,hi=-120.,120.
    for _ in range(60):
        z=(lo+hi)/2
        if np.clip(b+z,1.55,5.75).mean()<avg:lo=z
        else:hi=z
    out=bytearray(perm.astype('<u2').tobytes()+b'O'+bytes([20]))
    for idx,rate in zip(perm.reshape(20,-1),np.clip(b+lo,1.55,5.75)):
        x=np.ascontiguousarray(X[:,idx])
        w=np.ascontiguousarray(W[:,idx])
        plan=factor(x-x.mean(0),2.)
        block=matrix(w,plan,int(rate*w.size/8))[0]
        out.extend(frame(b'E'+block))
    assert len(out)<=limit
    return bytes(out)
def apply(buf,g):
    f=io.BytesIO(buf)
    p=np.frombuffer(f.read(2*H),'<u2')
    assert np.array_equal(np.sort(p),np.arange(H))
    assert f.read(2)==b'O'+bytes([20])
    z=np.zeros((len(g),D),'f')
    for idx in p.reshape(20,-1):
        block=readframe(f)
        assert block[:1]==b'E'
        z+=g[:,idx]@recover(block[1:],(D,len(idx))).T
    assert not f.read(1)
    return z
def build():
    m=Model()
    tok=np.load('cal7.npy')
    assert tok.shape==(6,129)
    x=m.emb(tok.ravel())
    state=ROOT/'progress.npz'
    history=[]
    if state.exists():
        with np.load(state,allow_pickle=False) as t:
            x=t['x']
            history=json.loads(str(t['history']))
        for rec in history:assert sha(ROOT/rec['file'])==rec['hash']
    j=4*129
    for i in range(len(history),28):
        g=pre(m,i,x,129)
        W,src=original(i)
        Y=g@W.T
        v=encode(W,g[:j],m.parts[down(i)][1])
        del W
        dst=ROOT/f'down{i}.bin'
        atomic(dst,v)
        z=apply(dst.read_bytes(),g)
        old=m.output(i,g)
        def err(w):
            return float(((Y[j:]-w[j:])**2).sum(dtype='d')/(Y[j:]**2).sum(dtype='d'))
        rec=dict(i=i,file=dst.name,hash=sha(dst),src=src,a=err(old),b=err(z),bytes=len(v))
        history.append(rec)
        x+=z
        del g,z,old,Y
        save(state,x=x,history=json.dumps(history))
        print(rec,flush=True)
    atomic(ROOT/'records.json',json.dumps(history,indent=2).encode())
def export(choice):
    history=json.loads((ROOT/'records.json').read_text())
    assert len(history)==28
    changes={}
    for rec in history:
        if choice=='all' or (choice=='pick' and rec['b']<rec['a']):
            p=ROOT/rec['file']
            assert sha(p)==rec['hash']
            changes[down(rec['i'])]=p
    dest=ROOT/(choice+'.qo')
    part=dest.with_suffix('.partial')
    with F.open('rb') as f,part.open('wb') as out:
        magic,a,b,n=struct.unpack('<4sIIQ',f.read(20))
        assert magic==b'QE81'
        out.write(struct.pack('<4sBIIQ',b'QO91',0,a,b,n))
        out.write(f.read(a+b))
        out.write(frame(utf() if choice!='base' else b''))
        for k,(o,j,shape) in BASE.parts.items():
            f.seek(o)
            body=changes[k].read_bytes() if k in changes else f.read(j)
            meta=json.dumps([k,shape],separators=(',',':')).encode()
            out.write(struct.pack('<BHI',int(k in changes),len(meta),len(body)))
            out.write(meta)
            out.write(body)
    part.replace(dest)
    size=dest.stat().st_size
    print(choice,size,8*size/n,sha(dest))
    assert 8*size<=2.5*n
    return dest
def score(choice):
    p=export(choice)
    m=Model(p)
    digest=sha(p)
    t=np.load('test7.npy')
    ref=json.loads(Path('ref_score.json').read_text())
    assert t.shape==(24,129) and ref['n']==3072
    windows=[]
    for i,row in enumerate(t):
        f=ROOT/f'{choice}_{i:02}.json'
        if not f.exists():
            x=m.emb(row)
            for j in range(28):
                g=pre(m,j,x,len(row))
                x+=m.output(j,g)
                del g
            y=norm(x,m.get('model.norm.weight'),m.cfg['rms_norm_eps'])
            r=metrics(m,row[None,:],y)
            r.update(model_sha=digest,window=i,test_sha=sha('test7.npy'))
            atomic(f,json.dumps(r).encode())
        r=json.loads(f.read_text())
        assert (r['model_sha'],r['window'],r['test_sha'])==(digest,i,sha('test7.npy'))
        windows.append(r['samples'][0])
        print(choice,i,r['ppl'],flush=True)
    v=np.asarray(windows)
    delta=v[:,0]-np.asarray(ref['samples'])[:,0]
    rng=np.random.default_rng(20261220)
    bs=delta[rng.integers(0,len(delta),size=(20000,len(delta)))].mean(1)
    out=dict(sha=digest,bytes=p.stat().st_size,bpw=8*p.stat().st_size/m.params,
        ppl=float(np.exp(v[:,0].mean())),acc=float(v[:,1].mean()),
        delta_pct=float(100*np.expm1(delta.mean())),
        upper95_pct=float(100*np.expm1(np.quantile(bs,.95))),
        samples=windows)
    atomic(ROOT/(choice+'_summary.json'),json.dumps(out,indent=2).encode())
    print({k:v for k,v in out.items() if k!='samples'})
if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('build','base','utf','all','pick'):
        raise SystemExit('resume9.py build | base | utf | all | pick')
    if sys.argv[1]=='build':build()
    else:score(sys.argv[1])
