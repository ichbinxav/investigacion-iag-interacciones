"""Simulate exact same-length substitution of the two FP16 records. Hash and decode substituted stream."""
from guard import random_matched
from model import *
from fp_stream import Stream
from lexicon import lex
from pathlib import Path
import multilingual
_,M,C=lex();rng=np.random.default_rng(8149)
m=Model(1000,'utfc');src=Stream();changes={};p=Path(sys.argv[1])
for i,(k,mask,a) in enumerate([('gpt_neox.embed_in.weight',M>0,206073528),('embed_out.weight',C,28344)]):
 dest=p/('rnd'+str(i)+'.dat')
 if not dest.exists():
    sel=random_matched(mask,m.mapping,rng)
    src.seek(a);mat=np.memmap(src.fp,mode='r',dtype='<f2',shape=(50304,2048))
    assert src.hashes[str(a)+'-'+str(a+206045184)]==json.load(open('rows1.json'))[str(a)+'-'+str(a+206045184)]
    arr=mat[sel].astype('f')
    if i:arr-=mat.mean(0,dtype=np.float32)
    del mat
    data=frame(m.mapping[sel].astype('<u2').tobytes())+b'F'+arr.astype('<f2').tobytes()
    dest.write_bytes(data)
 else:
    sel=random_matched(mask,m.mapping,rng)
    data=dest.read_bytes()
 _,_,o,n=m.idx['_fix'+str(i)][0];assert len(data)==n
 changes[o]=data
 ix,b=unframe(data);ix=np.frombuffer(ix,'<u2').astype('i');assert np.array_equal(ix,m.mapping[sel])
 assert b[:1]==b'F'
 m.repairs[k]=ix,np.frombuffer(b,dtype='<f2',offset=1).reshape(len(ix),2048).astype('f')
if src.fp:src.fp.close()
def sha():
 s=hashlib.sha256();f=m.file;f.seek(0)
 for off,b in sorted(changes.items()):
    while f.tell()<off:s.update(f.read(min(1<<20,off-f.tell())))
    s.update(b);f.seek(len(b),1)
 while block:=f.read(1<<20):s.update(block)
 assert f.tell()==m.bytes
 return s.hexdigest()
t=time.time()
ids=np.load(Path(sys.argv[2])/'ud.npy').reshape(8,8,65)[:,:2,:].reshape(-1,65)
v=multilingual.score(m,ids,M,C)
r=dict(n=1000,tag='random',N=m.total,stored=m.bytes,sha256=sha(),seconds=time.time()-t,rss=multilingual.resource.getrusage(multilingual.resource.RUSAGE_SELF).ru_maxrss,
        ppl=np.exp(np.mean(v['nll'])/64),acc=np.mean(v['hits'])/64,tokens=len(ids)*64,**v)
json.dump(r,open('1000_random_ud.json','w'))
print('random',r['tokens'],r['ppl'],r['acc'],r['sha256'])
