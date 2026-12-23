import get7
from get7 import *
import tempfile,shutil
original=np.load('larger/ids.npy');p=tmp/'tok7.json'
tok=Tokenizer.from_file(str(p))
ids=np.array(tok.encode(Path('corpus/wikitext-test.txt').read_text()[:350000],add_special_tokens=False).ids,dtype=np.int32)
rows=ids[:len(ids)//32*32].reshape(-1,32)
ok=np.flatnonzero(rows.max(1)<20000)
old=ok[np.linspace(0,len(ok)-1,16,dtype=int)]
assert np.array_equal(original[16:],rows[old])
remain=np.setdiff1d(ok,old);take=remain[np.linspace(0,len(remain)-1,16,dtype=int)]
assert len(set(map(tuple,np.vstack([original,rows[take]]))))==48
print('test2',take.tolist(),flush=True)
np.save('larger/idsB.npy',rows[take]);out=tmp/'hold'
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as work:
    get7.tmp=Path(work)
    inputs(rows[take])
    X=np.load(tmp/'act7.npy',mmap_mode='r')
    np.save(out/'act7.npy',np.vstack([X[:512],np.load(Path(work)/'act7.npy')]))
    (out/'down.bf16').symlink_to((tmp/'down.bf16').absolute())
