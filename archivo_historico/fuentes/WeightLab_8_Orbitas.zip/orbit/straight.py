"""Install exact same guards on unmodified body and embeddings. Share only the repeated projection vector."""
from orbit import *
def write(n,folder):
 t=time.time();base=Model(n,'mix' if n==1000 else 'pkg25');guard=Model(n,'utfc' if n==1000 else 'utf')
 assert np.array_equal(base.mapping,guard.mapping)
 name=f'{n}_straight';path=folder/(name+'.bin')
 writer=Writer.__new__(Writer);writer.name=str(path);writer.f=path.open('wb');writer.idx=[];writer.n=0
 writer.add('_order',0,[0],z(np.argsort(base.mapping).astype('<u2').tobytes()))
 for k in ['_fix0','_fix1','_tokenizer','_config']:
    writer.add(k,0,[0],read(guard,k)[1])
 u=unframe(read(base,'embed_out.weight')[1][1:])[0]
 writer.add('_axis',0,[0],u)
 for k,arr in base.idx.items():
    for i,sh,o,size in arr:
        base.file.seek(o);b=base.file.read(size)
        if k=='embed_out.weight':
            assert b[:1]==b'P'
            v,r=unframe(b[1:]);assert u==v
            a,r=unframe(r)
            b=(b'K'+a if n==1000 else b'J'+np.frombuffer(a,'<f4').astype('<f2').tobytes())+r
        writer.add(k,i,sh,b)
 writer.finish();assert writer.n==base.total and path.stat().st_size*8<=2.5*base.total
 with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 print(name,sha,flush=True)
 json.dump(dict(sha256=sha,seconds=time.time()-t,rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,bytes=path.stat().st_size,N=base.total),open(name+'_size.json','w'))
 dest=Path(name+'.bin')
 if not dest.exists() and dest.absolute()!=path.absolute():dest.symlink_to(path.absolute())
if __name__=='__main__':write(int(sys.argv[2]),Path(sys.argv[1]))
