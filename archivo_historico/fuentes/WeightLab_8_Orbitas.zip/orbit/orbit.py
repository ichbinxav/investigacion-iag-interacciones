"""Equivalent permutations and variable-rate E8 bands, with optional upstream error compensation."""
from pack import *
from e8 import matrix,factor,recover
import entropy,lzma,resource,hashlib
from pathlib import Path
from scipy.linalg import cho_factor,cho_solve
def rpm(v):return float(np.sqrt(np.mean(v*v)))
def ratecurve(importance,average):
 s=np.log2(importance.clip(1e-12));lo=-120.;hi=120.
 for _ in range(60):
    mid=(hi+lo)/2
    if np.clip(mid+s,1.55,5.75).mean()<average:lo=mid
    else:hi=mid
 return np.clip(s+lo,1.55,5.75)
def permute_up(b,sh,perm):
 m,d=sh
 assert b[:5]==b'E'+bytes(4) and m==len(perm)
 off=5+2*d;stream=off+2*m
 codes=entropy.decode(b[stream:]).reshape(m,d)
 a=np.frombuffer(b,dtype='<f2',count=m,offset=off)
 return b[:off]+a[perm].tobytes()+entropy.encode(codes[perm].reshape(-1,1))
def read(m,k):
 _,sh,o,n=m.idx[k][0];m.file.seek(o)
 return sh,m.file.read(n)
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
    if tag in ('joint','local','reverse'):
        xt=xc/rms[jj];gram=xt.T@xt;gram.flat[::w+1]+=.55*len(X)
        pred=cho_solve(cho_factor(gram,check_finite=False),xt.T@R,check_finite=False)
        alpha={'joint':.22,'local':.22,'reverse':-.22}[tag]
        target=u+alpha*(pred/rms[jj,None]).T
    else:target=u
    plan=None if tag=='iso' else factor(xc,2. if tag in ('shrink','pooled') else .12)
    limit=int(rate*u.size/8)
    block,_=matrix(target,plan,limit)
    v=recover(block,u.shape)
    R+=x@(u-v).T
    output+=frame(b'E'+block)
    pieces.append([len(block),round(float(rate),5),rpm(R)])
 assert len(output)<=maxbytes
 return perm,bytes(output),dict(rms_initial=sqstart,bands=pieces,importance=s.tolist())
def build(num,tag,folder,until=None):
 start=time.time()
 ids=np.load('cal.npy')[:6 if num==1000 else 12]
 base='mix' if num==1000 else 'pkg25'
 m=Model(num,base);teacher=Model(num,'fp')
 lib={};log=[]
 def track(x,k,hook):
    if k.endswith('mlp.dense_4h_to_h'):m.capture=x
    y=Model.linear(m,x,k,hook)
    if k.endswith('mlp.dense_4h_to_h'):m.old=y
    return y
 def adjust(l,y):
    K=f'gpt_neox.layers.{l}.mlp.dense_';up=K+'h_to_4h';down=K+'4h_to_h'
    Y=y.reshape(-1,m.dim);T=np.load(folder/f'{num}_t{l}.npy').reshape(Y.shape)
    X=m.capture.reshape(len(Y),-1);old=m.old.reshape(Y.shape);other=Y-old
    goal=T-other
    _,sh,off,capacity=m.idx[down+'.weight'][0]
    W=teacher.weight(down+'.weight')
    b=m.weight(down+'.bias')
    obj=goal-b
    if tag=='local':obj=X@W.T
    perm,data,r=bands(W,X,obj,capacity,tag,l)
    del W
    upshape,ud=read(m,up+'.weight');ub=m.weight(up+'.bias')
    moved=permute_up(ud,upshape,perm)
    v=unpack(sh,data)
    result=X[:,perm]@v.T+b
    if tag in ('joint','local','reverse'):
        # same 50% bias damping in each of these controls
        target_bias=(b+.5*(goal-result).mean(0)).astype('<f2').astype('f')
        result+=target_bias-b
    else:target_bias=b
    new=other+result
    original=rpm(T-Y);after=rpm(T-new)
    # retain baseline if a proposal worsens total squared error on this layer (except raw ablation)
    accept=after<=original or tag in ('plain','shuffle','sort','water','local','reverse')
    if accept:
        # only store the smaller new data; permute the up matrix again at export
        lib[l]=(perm,data,target_bias)
    r.update(layer=l,original_rms=original,new_rms=after,accepted=accept,
             byte_difference=len(data)-capacity+len(moved)-len(ud),up_bytes=len(moved),down_bytes=len(data))
    log.append(r)
    print(tag,l,round(original,5),round(after,5),accept,r['byte_difference'],round(time.time()-start,1),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    return new.reshape(y.shape) if accept else y
 m.linear=track;m.adjust=adjust
 m.hidden(ids)
 json.dump(log,open(f'{num}_{tag}_layers.json','w'))
 tok=lzma.compress(Path('tokenizer.json').read_bytes());cfg=Path('config1.json' if num==1000 else 'config70.json').read_bytes()
 name=f'{num}_{tag}';dest=folder/(name+'.bin')
 # supply normal Writer another output stream without touching the old model
 out=Writer.__new__(Writer);out.name=str(dest);out.f=open(dest,'wb');out.idx=[];out.n=0
 out.add('_tokenizer',0,[0],tok);out.add('_config',0,[0],cfg)
 if hasattr(m,'mapping'):out.add('_order',0,[0],z(np.argsort(m.mapping).astype('<u2').tobytes()))
 for k,rows in m.idx.items():
    for i,sh,o,n in rows:
        m.file.seek(o);b=m.file.read(n)
        if 'layers.' in k:
            l=int(k.split('.')[2])
            if l in lib:
                p,data,bias=lib[l]
                if k.endswith('dense_h_to_4h.weight'):b=permute_up(b,sh,p)
                if k.endswith('dense_h_to_4h.bias'):b=b'F'+np.frombuffer(b,'<f2',offset=1)[p].tobytes()
                if k.endswith('dense_4h_to_h.weight'):b=data
                if k.endswith('dense_4h_to_h.bias'):b=b'F'+bias.astype('<f2').tobytes()
        out.add(k,i,sh,b)
 out.finish();assert out.n==m.total
 assert dest.stat().st_size*8<=2.5*m.total
 with dest.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 print('complete',name,dest.stat().st_size,sha,flush=True)
 json.dump(dict(sha256=sha,seconds=time.time()-start,rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,bytes=dest.stat().st_size,N=m.total),open(name+'_size.json','w'))
if __name__=='__main__':
 folder=Path(sys.argv[1]);num=int(sys.argv[2])
 for tag in sys.argv[3:]:build(num,tag,folder)
