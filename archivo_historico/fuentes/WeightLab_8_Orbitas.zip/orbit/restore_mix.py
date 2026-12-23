"""Reconstruct the initial 1B file from straight. No re-quantization, no original model required."""
from orbit import *
class Count:
 def __init__(self):self.h=hashlib.sha256();self.size=0
 def tell(self):return self.size
 def write(self,b):self.h.update(b);self.size+=len(b)
def rebuild(check):
 m=Model(1000,'straight');p=Path('1000_mix.bin')
 out=Writer.__new__(Writer);out.name=str(p);out.idx=[];out.n=0;out.f=Count() if check else p.open('xb')
 first=True
 for k,arr in m.idx.items():
    if k.startswith('_'):continue
    for i,sh,o,size in arr:
        if first and k=='gpt_neox.embed_in.weight':
            out.add('_order',0,[0],z(np.argsort(m.mapping).astype('<u2').tobytes()));first=False
        m.file.seek(o);b=m.file.read(size)
        if k=='embed_out.weight':
            assert b[:1]==b'K'
            b=b'P'+frame(m.axis)+frame(b[1:1+4*sh[0]])+b[1+4*sh[0]:]
        out.add(k,i,sh,b)
 if check:
    ix=z(json.dumps(out.idx).encode());out.f.write(ix+struct.pack('<I',len(ix)))
    sha=out.f.h.hexdigest()
 else:
    out.finish()
    with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 print(sha);assert sha==json.load(open('1000_mix_new8.json'))['sha256']
if __name__=='__main__':rebuild('--check' in sys.argv)
