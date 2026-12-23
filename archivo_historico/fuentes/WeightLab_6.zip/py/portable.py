from select6 import *
import lzma,zipfile
from eval6 import run
meta=lzma.compress(Path('tokenizer.json').read_bytes())
def container(tag):
 with zipfile.ZipFile(tag+'.bundle','w',compression=zipfile.ZIP_STORED) as f:
    f.write(path(tag),path(tag).name)
    f.writestr('tokenizer.json.xz',meta)
    f.write('config70.json')
 with zipfile.ZipFile(tag+'.bundle') as f:
    assert f.testzip() is None
    assert lzma.decompress(f.read('tokenizer.json.xz'))==Path('tokenizer.json').read_bytes()
 return Path(tag+'.bundle').stat().st_size
def encode(tag,g,original,bits):
 w=init(tag);m=Model(70,original);k='gpt_neox.embed_in.weight'
 for i,sh,off,n in m.idx[k]:
    m.file.seek(off);w.add(k,i,sh,m.file.read(n))
 cap=int(bits*src.total/8)-w.f.tell()-len(meta)-6800
 data=np.load('menus/'+g+'.npz');j,r=optimize(**data,cap=cap)
 for (i,b),ix in zip(grid(W),j):w.add('embed_out.weight',i,b.shape,Path(f'bank/{i}-{ix}').read_bytes())
 w.finish();size=container(tag);assert size*8<=bits*src.total
 r.update(archive_bytes=size,archive_bpw=8*size/src.total)
 json.dump(r,open(tag+'_bound.json','w'))
 print(tag,size,r['archive_bpw'],flush=True)
 run(tag)
if __name__=='__main__':
 print('safe',container('safe')*8/src.total,flush=True)
 encode('pkg25','1.24','c124',2.5)
 encode('pkg3','level3','level3',3)
