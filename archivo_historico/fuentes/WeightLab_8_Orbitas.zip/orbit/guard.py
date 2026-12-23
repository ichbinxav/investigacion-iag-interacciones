"""Escapes for input rows ending in an unfinished UTF-8 scalar, output rows starting with a continuation."""
from orbit import *
from lexicon import lex
def random_matched(target,mapping,rng):
 # Same empirical vocabulary rank block counts as the targeted variant
 result=[]
 for i in np.unique(mapping[target]//1024):
    pool=np.flatnonzero((mapping//1024==i)&~target)
    result.extend(rng.choice(pool,int((mapping[target]//1024==i).sum()),replace=False))
 return np.sort(result)
def build_guard(n,variant,folder):
 t=time.time();m=Model(n,'joint');_,M,C=lex()
 rng=np.random.default_rng(8149)
 if n==70:full=Model(n,'fp')
 name=str(n)+'_'+variant
 path=folder/(name+'.bin')
 writer=Writer.__new__(Writer);writer.name=str(path);writer.f=path.open('wb');writer.idx=[];writer.n=0
 writer.add('_order',0,[0],z(np.argsort(m.mapping).astype('<u2').tobytes()))
 for i,(k,mask) in enumerate([('gpt_neox.embed_in.weight',M>0),('embed_out.weight',C)]):
    if variant=='compact' or (variant=='entry' and i) or (variant=='exit' and not i):continue
    ix=random_matched(mask,m.mapping,rng) if variant=='random' else np.flatnonzero(mask)
    if n==70:
        arr=np.empty((len(ix),512),'f')
        for j,w in full.stream(k):
            loc=(ix>=j)&(ix<j+len(w));arr[loc]=w[ix[loc]-j]
        if i:
            # match the softmax-invariant centering used by this output code
            mu=sum(w.sum(0,dtype='d') for j,w in full.stream(k))/50304
            arr-=mu.astype('f')
        b=b'E'+matrix(arr,None,int(arr.size*6/8)-1)[0]
    else:
        assert variant in ('utfc','utfraw')
        arr=np.load(folder/('rows'+('out' if i else 'in')+'.npy'))
        assert arr.shape==(len(ix),2048)
        if i and variant=='utfc':arr=arr.astype('f')-np.load(folder/'rowsmean.npy')
        b=b'F'+arr.astype('<f2').tobytes()
    writer.add('_fix'+str(i),0,[0],frame(m.mapping[ix].astype('<u2').tobytes())+b)
 if n==70:
    u=unframe(read(m,'embed_out.weight')[1][1:])[0]
    writer.add('_axis',0,[0],u)
 for k,arr in m.idx.items():
    for i,sh,o,size in arr:
        m.file.seek(o);b=m.file.read(size)
        if k=='embed_out.weight' and n==70:
            assert b[:1]==b'P'
            v,r=unframe(b[1:]);assert u==v
            a,r=unframe(r)
            b=b'J'+np.frombuffer(a,'<f4').astype('<f2').tobytes()+r
        writer.add(k,i,sh,b)
 writer.finish();assert writer.n==m.total and path.stat().st_size*8<=2.5*m.total
 with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 print(name,sha,flush=True)
 json.dump(dict(sha256=sha,seconds=time.time()-t,rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,bytes=path.stat().st_size,N=m.total),open(name+'_size.json','w'))
 dest=Path(name+'.bin')
 if not dest.exists() and dest.absolute()!=path.absolute():dest.symlink_to(path.absolute())
if __name__=='__main__':
 for variant in sys.argv[3:]:build_guard(int(sys.argv[2]),variant,Path(sys.argv[1]))
