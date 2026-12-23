import numpy as np,ctypes as ct,importlib.util,json,tempfile
from pathlib import Path
from persistente import Index,lib,save,load
p=Path(__file__).resolve().parents[1]/'interacciones_cero_x'/'exact.py'
s=importlib.util.spec_from_file_location('reference_x',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
rng=np.random.default_rng(20261223)
count=0;cached=0;reconstructed=0
for n in (16,64,80,144,256):
 for kind in range(3):
    q=rng.integers(-64,64,(n,512),dtype='i1')
    row=rng.uniform(0,.1,n).astype('f2').astype('f')
    k=rng.uniform(-1,1,n).astype('f')
    u=rng.uniform(-.01,.01,512).astype('f')
    if kind==1:q[::2]=q[0];row[::2]=row[0];k[::2]=k[0]
    if kind==2:row[:n//2]=np.float16(2**-24);q[-3:]=0;k[-3:]=0
    W=(q.astype('f')*.5*row[:,None]+k[:,None]*u).astype('f')
    ids=np.argsort(-(W@u)).astype('i4')
    a=Index.__new__(Index);a.n=n;a.mode=1;a.ptr=lib.build(n,*[x.ctypes.data for x in (q,row,k,u,ids)])
    assert a.ptr
    with tempfile.TemporaryDirectory() as d:
     path=Path(d)/'sidecar.ic19';save(a,path);b=load(path,6)
     for i,w in enumerate(W):
        assert np.array_equal(a.reconstruct(i).view('u4'),w.view('u4'))
        assert np.array_equal(b.reconstruct(i).view('u4'),w.view('u4'));reconstructed+=1
     for x in (np.zeros(512,'f'),np.full(512,1024,'f'),np.full(512,-1024,'f'),rng.standard_normal(512).astype('f'),u,-u,W[-1],np.full(512,np.nextafter(np.float32(0),np.float32(1)),'f'),np.full(512,np.float32(1e30),'f')):
        ref=m.rank(W,x)
        assert a.ask(x,1)[:3].tolist()==ref;count+=1
        assert b.ask(x)[:3].tolist()==ref;cached+=1
     # reject truncated sidecar on load
     del b
     with open(path,'r+b') as f:f.truncate(20)
     try:load(path);raise AssertionError('truncated accepted')
     except ValueError:pass
r=dict(exact_queries=count,cached_queries=cached,bitwise_rows=reconstructed)
Path('adversarial.json').write_text(json.dumps(r,indent=2));print(r)
from persistente import save_bound,load_bound
from producto import Native
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'sidecar.ic19';checkpoint=Path(d)/'checkpoint';checkpoint.write_bytes(b'synthetic test checkpoint')
    manifest=save_bound(a,p,checkpoint)
    v=Native(p,manifest['checkpoint_sha256'])
    x=rng.standard_normal(512).astype('f')
    assert v.top3(np.zeros(512,'f'))==[0,1,2] and v.index is None
    assert v.top3(x)==m.rank(W,x) and v.top3(2*x)==m.rank(W,2*x)
    assert v.top3(-x)==m.rank(W,-x)
    del v
    with open(p,'r+b') as f:f.seek(40);b=f.read(1);f.seek(40);f.write(bytes([b[0]^1]))
    try:load_bound(p,manifest['checkpoint_sha256'],verify=True);raise AssertionError('hash mismatch accepted')
    except ValueError:pass
r['zero_projective_and_manifest']=True
Path('adversarial.json').write_text(json.dumps(r,indent=2))
