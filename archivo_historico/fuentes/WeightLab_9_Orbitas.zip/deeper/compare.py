"""Equivalent band format to orbit/layer7.py, tiled E8 encoder and decoder."""
import hashlib, json, struct, time, resource
import numpy as np
from e8 import factor,points,lattice,rans

def ratecurve(importance,average):
 s=np.log2(importance.clip(1e-12));lo=-120.;hi=120.
 for _ in range(60):
    mid=(hi+lo)/2
    if np.clip(mid+s,1.55,5.75).mean()<average:lo=mid
    else:hi=mid
 return np.clip(s+lo,1.55,5.75)

def band(W,ix,plan,limit,bf,wlscale=None):
 m,d=len(W),len(ix)
 scale=plan[0] if plan else wlscale[ix]
 base=np.empty((m,d),dtype='f')
 rms=np.empty((m,1),dtype='f')
 for i in range(0,m,256):
    t=base[i:i+256]
    t[:]=bf(W[i:i+256,ix])*scale
    rms[i:i+256]=np.sqrt((t*t).mean(1,keepdims=True)).clip(1.e-7)
 del t
 pay=limit-2*(m+d)-4
 target=8*pay/base.size
 g=2**(target-2.057)
 sample=base[::m//128]/rms[::m//128]
 for j in range(2):
    sy=lattice.quant(sample*g)[1]
    cnt=np.bincount(sy.reshape(-1).astype('i')+32768)
    prob=cnt[cnt>0]/sy.size
    ent=-(prob*np.log2(prob)).sum()
    g*=2**(target-ent-.025)
 prefix=struct.pack('<I',0)+scale.astype('<f2').tobytes()
 sym=np.empty((m,d),dtype='i2')
 for it in range(10):
    row=(rms/g).clip(1.e-7).astype('<f2')
    for i in range(0,m,256):
        sl=slice(i,i+256)
        val,sym[sl]=points(base[sl]/row[sl].astype('f'),plan)
        assert np.array_equal(val,lattice.decode(sym[sl]))
    raw=rans.encode(sym.reshape(-1,1))
    if len(raw)<=pay:
        del base
        assert np.array_equal(sym,rans.decode(raw).reshape(m,d))
        return prefix+row.tobytes()+raw
    g*=2**(target-8*len(raw)/(m*d)-.025)
 raise ValueError('infeasible')

def apply(block,x,z):
 m=len(z.T);d=x.shape[1]
 assert block[:4]==bytes(4)
 coeff=np.frombuffer(block,'<f2',d+m,4).astype('f')
 scale=coeff[:d];row=coeff[d:]
 sym=rans.decode(block[4+2*(d+m):],max_elements=m*d).reshape(m,d)
 for i in range(0,m,256):
    sl=slice(i,i+256)
    value=lattice.decode(sym[sl])*row[sl,None]/scale
    z[:,sl]+=x@value.T

def run(l,g,W,Y,wd,bf,info,matched=None):
 T=len(g)//2
 X=g[:T]
 d,h=W.shape;nb=37
 rms=np.sqrt((X*X).mean(0)).clip(1e-7)
 r7=np.sqrt(np.mean(X*X,axis=0)).clip(1e-8)
 wlscale=np.clip((r7/np.median(r7))**.45,.25,5).astype('<f2').astype('f')
 total=np.zeros(h,dtype='d')
 for i in range(0,d,32):
    v=bf(W[i:i+32]);total+=np.square(v,out=v).sum(0,dtype='d')
 del v
 imp=rms*np.sqrt(total/d)
 imp*=np.sqrt(.5+.5*np.mean(rms*rms)/(rms*rms))
 if matched is None:
    wlreference(l,g,W,Y,wd,bf,info,wlscale)
    configs=[('plain',2.5),('pooled',2.5),('wl7',2.5),('plain',4)]
 else:configs=[('pooled',2.5)]
 for tag,bits in configs:
    start=time.perf_counter()
    perm=np.arange(h) if tag!='pooled' else np.argsort(-imp,kind='stable')
    head=struct.pack('<4sII',b'QW8A',d,h)+perm.astype('<u2').tobytes()+b'O'+bytes([nb])
    budget=matched if matched is not None else int(bits*W.size/8)
    rate=(budget-len(head)-nb*5-80)*8/W.size
    s=np.sqrt(np.mean(imp[perm].reshape(nb,-1)**2,axis=1))
    rates=ratecurve(s,rate) if tag=='pooled' else np.full(nb,rate)
    digest=hashlib.sha256(head);size=len(head)
    out=np.zeros_like(Y);pieces=[]
    for ix,r in zip(perm.reshape(nb,-1),rates):
        x=np.ascontiguousarray(g[:,ix])
        xc=x[:T]-x[:T].mean(0);plan=None if tag=='wl7' else factor(xc,2. if tag=='pooled' else .12)
        block=band(W,ix,plan,int(r*d*len(ix)/8),bf,wlscale)
        del plan
        digest.update(struct.pack('<I',len(block)+1)+b'E'+block)
        size+=5+len(block);pieces.append([len(block),float(r)])
        apply(block,x,out)
    assert size<=budget
    e=((Y-out)**2).reshape(-1,32*d).sum(1,dtype='d')
    y=(Y**2).reshape(-1,32*d).sum(1,dtype='d')
    n=len(e)//2
    rec=dict(layer=l,tag=tag,bits=bits,params=W.size,bytes=size,bpw=size*8/W.size,
         SSE=e.tolist(),signal=y.tolist(),cal=e[:n].sum()/y[:n].sum(),
         test=e[n:].sum()/y[n:].sum(),seconds=time.perf_counter()-start,
         maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
         sha256=digest.hexdigest(),bands=pieces)
    if matched is not None:
        tag=rec['tag']='matched'
        rec['cap_bytes']=matched
    (wd/f'l{l}_{tag}{bits}.json').write_text(json.dumps(rec,indent=2))
    info(l,tag,bits,'bpw',rec['bpw'],'test',rec['test'])
    del out

def global_wl(W,bf,scale,limit):
 """Exactly the WL7 matrix transform over all columns with an rANS stream.
 Process 128-row stripes to control memory. The scale replaces the usual ones.
 """
 m,d=W.shape
 pay=limit-2*(m+d)-4
 target=8*pay/W.size;g=2**(target-2.057)
 rms=np.empty((m,1),dtype='f')
 for i in range(0,m,128):
    t=bf(W[i:i+128])*scale
    rms[i:i+128]=np.sqrt((t*t).mean(1,keepdims=True)).clip(1.e-7)
 stride=max(1,m//128)
 sample=bf(W[::stride])*scale/rms[::stride]
 for j in range(2):
    sy=lattice.quant(sample*g)[1]
    cnt=np.bincount(sy.reshape(-1).astype('i')+32768)
    prob=cnt[cnt>0]/sy.size
    ent=-(prob*np.log2(prob)).sum()
    g*=2**(target-ent-.025)
 del sample,sy,t
 prefix=struct.pack('<I',0)+scale.astype('<f2').tobytes()
 sym=np.empty((m,d),dtype='i2')
 for it in range(10):
    row=(rms/g).clip(1.e-7).astype('<f2')
    for i in range(0,m,128):
        sl=slice(i,i+128)
        val,sym[sl]=lattice.quant(bf(W[sl])*scale/row[sl].astype('f'))
        assert np.array_equal(val,lattice.decode(sym[sl]))
    raw=rans.encode(sym.reshape(-1,1))
    if len(raw)<=pay:
        checksum=hashlib.sha256(sym).digest()
        del sym
        assert hashlib.sha256(rans.decode(raw)).digest()==checksum
        return prefix+row.tobytes()+raw
    g*=2**(target-8*len(raw)/(m*d)-.025)
 raise ValueError('infeasible')

def wlreference(l,g,W,Y,wd,bf,info,wlscale):
 start=time.perf_counter()
 d,h=W.shape
 bits=2.5
 head=struct.pack('<4sII',b'QW7A',d,h)
 budget=int(W.size*bits/8)
 block=global_wl(W,bf,wlscale,budget-len(head));size=len(head)+len(block)
 assert size<=budget
 out=np.zeros_like(Y)
 apply(block,g,out)
 e=((Y-out)**2).reshape(-1,32*d).sum(1,dtype='d')
 y=(Y**2).reshape(-1,32*d).sum(1,dtype='d')
 n=len(e)//2
 rec=dict(layer=l,tag='global7',bits=bits,params=W.size,bytes=size,bpw=size*8/W.size,
         SSE=e.tolist(),signal=y.tolist(),cal=e[:n].sum()/y[:n].sum(),
         test=e[n:].sum()/y[n:].sum(),seconds=time.perf_counter()-start,
         maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
         sha256=hashlib.sha256(head+block).hexdigest())
 (wd/f'l{l}_global7_{bits}.json').write_text(json.dumps(rec,indent=2))
 info(l,'global7',bits,'bpw',rec['bpw'],'test',rec['test'])
