"""Write the selected scales and bias bytes directly inside the weight stream; no sidecar in deployment."""
from validate7 import obtain
from joint7 import digest
import sys,zipfile,hashlib,lzma,json
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir(exist_ok=True)
tok=lzma.compress(Path('tokenizer.json').read_bytes())
res={}
for n,t,m in [(70,'pkg25','jointmenu'),(70,'pkg3','base'),(70,'safe','base'),(1000,'mix','joint')]:
    key=f'{n}_{t}_{m}'
    data=json.load(open(key+'_fresh7.json'))
    p=root/f'{n}_w7.bin'
    q=obtain(n,t,m);sha=digest(q,p)
    assert sha==data['sha256']
    bundle=root/(key+'.zip')
    with zipfile.ZipFile(bundle,'x',compression=zipfile.ZIP_STORED) as f:
        f.write(p,p.name)
        f.writestr('tokenizer.json.xz',tok)
        f.write('config70.json' if n==70 else 'config1.json','config.json')
    with zipfile.ZipFile(bundle) as f:
        assert f.testzip() is None
        with f.open(p.name) as w:assert hashlib.file_digest(w,'sha256').hexdigest()==sha
        assert lzma.decompress(f.read('tokenizer.json.xz'))==Path('tokenizer.json').read_bytes()
    size=bundle.stat().st_size
    res[key]=dict(bytes=size,bpw=size*8/q.total,params=q.total,sha256_weights=sha,weights_bytes=p.stat().st_size)
    assert size*8/q.total <= (4 if t=='safe' else 3 if t=='pkg3' else 2.5)
    print(key,res[key],flush=True)
    p.unlink()
json.dump(res,open('portable7.json','w'),indent=2)
