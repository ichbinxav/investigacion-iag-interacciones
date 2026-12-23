from model import *
from pathlib import Path
import os,lzma,resource,hashlib
def test(num,tag,split):
 m=Model(num,tag)
 if '_tokenizer' in m.idx:
    for name in ['_tokenizer','_config']:
        _,_,o,n=m.idx[name][0];m.file.seek(o);b=m.file.read(n)
        if name=='_tokenizer':assert lzma.decompress(b)==Path('tokenizer.json').read_bytes()
        else:assert json.loads(b)['num_hidden_layers']==m.layers
    assert m.bytes*8/m.total<=2.5
 ids=np.load(split+'.npy')
 if split=='new8':ids=ids[::(4 if num==1000 else 2)]
 rs=[m.eval(chunk) for chunk in np.array_split(ids,2 if len(ids)>8 else 1)]
 r=rs[0].copy()
 r['count']=sum(v['count'] for v in rs);r['loss']=sum([v['loss'] for v in rs],[])
 r['ppl']=np.exp(np.mean(r['loss']));r['seconds']=sum(v['seconds'] for v in rs)
 r['accuracy']=sum(v['accuracy']*v['count'] for v in rs)/r['count']
 with open(m.path,'rb') as f:r['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
 r['maxrss']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 if '_tokenizer' in m.idx:assert r['sha256']==json.load(open(f'{num}_{tag}_size.json'))['sha256']
 json.dump(r,open(f'{num}_{tag}_{split}.json','w'))
 print(num,tag,split,r['count'],r['ppl'],r['accuracy'],r['seconds'],flush=True)
if __name__=='__main__':
 for tag in sys.argv[3:]:test(int(sys.argv[1]),tag,sys.argv[2])
