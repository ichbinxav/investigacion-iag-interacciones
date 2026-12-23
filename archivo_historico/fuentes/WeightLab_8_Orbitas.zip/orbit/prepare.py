"""Extract and verify fixed package, then supply tokenizer from inside it."""
from orbit import *
import zipfile
if len(sys.argv)>1:
 with zipfile.ZipFile(sys.argv[1]) as zf:
    for name in ('70_straight','70_utf','70_pkg25','70_pkg3','70_safe','1000_straight'):
        p=Path(name+'.bin')
        if not p.exists():
            import shutil
            with zf.open(p.name) as src,p.open('xb') as f:shutil.copyfileobj(src,f)
        record=Path(name+'_size.json')
        if not record.exists():record=Path(name+'_new8.json')
        with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads(record.read_text())['sha256']
        print('OK',p)
m=Model(70,'straight')
txt=lzma.decompress(read(m,'_tokenizer')[1])
assert hashlib.sha256(txt).hexdigest()=='c24618a1b3e6a38167beff1c72cffd126c3a66254347304b50547d12c5f25624'
p=Path('tokenizer.json')
if p.exists():assert p.read_bytes()==txt
else:p.write_bytes(txt)
