from pathlib import Path
import zipfile,hashlib,sys,json
p=Path(sys.argv[1])
files=['70_straight','70_utf','70_pkg25','70_pkg3','70_safe','1000_straight']
with zipfile.ZipFile(p,'x',compression=zipfile.ZIP_STORED) as z:
 for name in files:z.write(name+'.bin')
 for name in ('NOTICE','LICENSE-Pythia'):z.write(name)
with zipfile.ZipFile(p) as z:
 for name in files:
    fn=name+'.bin';record=Path(name+'_size.json')
    if not record.exists():record=Path(name+'_new8.json')
    with z.open(fn) as f:d=hashlib.file_digest(f,'sha256').hexdigest()
    assert d==json.loads(record.read_text())['sha256']
    print(fn,z.getinfo(fn).file_size,d,flush=True)
 assert z.testzip() is None
print(p.name,p.stat().st_size)
