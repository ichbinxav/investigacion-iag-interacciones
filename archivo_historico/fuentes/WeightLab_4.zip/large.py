"""One real, complete query matrix per checkpoint, using uncalibrated E8 on tiles.
Measurements cover these matrices alone. No language scores can be inferred."""
from codec import matrix,recover
from model import bf
from slices import specs,matrix as mmap_weights
import sys,json,numpy as np,struct,hashlib
from pathlib import Path
def run(m):
    a=mmap_weights(m)
    d=len(a);sse=0.;tot=0.;worst=0.
    path=Path(m+'/query.e8t')
    with path.open('wb') as f:
        f.write(struct.pack('<4sII',b'E8T1',d,128))
        for i in range(0,d,128):
            w=bf(a[i:i+128])
            b,k=matrix(w,None,int(w.size*2.5/8)-4-(12 if not i else 0))
            f.write(struct.pack('<I',len(b)));f.write(b)
    assert path.stat().st_size<=int(a.size*2.5/8)
    with path.open('rb') as f:
        assert struct.unpack('<4sII',f.read(12))==(b'E8T1',d,128)
        for i in range(0,d,128):
            w=bf(a[i:i+128]).astype('d')
            n=struct.unpack('<I',f.read(4))[0]
            y=recover(f.read(n),w.shape)
            e=((w-y)**2).sum();s=(w*w).sum();worst=max(worst,e/s);sse+=e;tot+=s
        assert not f.read(1)
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    stats=dict(N=a.size,raw=2*a.size,bytes=path.stat().st_size,bpw=8*path.stat().st_size/a.size,
               nmse=sse/tot,worst_tile_nmse=worst,sha256=sha)
    print(m,stats,flush=True)
    Path(m+'/large.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':
    for m in sys.argv[1:] or specs:run(m)
