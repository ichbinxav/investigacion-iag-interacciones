"""Reconstruye la serie y contrasta la copia distribuida, si existe."""
from pathlib import Path
import numpy as np, urllib.request, zipfile, hashlib
p=Path('../power7.zip')
if not p.exists():
    urllib.request.urlretrieve('https://archive.ics.uci.edu/static/public/235/individual+household+electric+power+consumption.zip',p)
assert hashlib.sha256(p.read_bytes()).hexdigest()=='9f84b46ade8a2d8e1286ec4b2b6c2987a45a755c59f263be3b3b3d10dfbda3ff'
with zipfile.ZipFile(p) as z, z.open('household_power_consumption.txt') as f:
    assert next(f).split(b';')[2]==b'Global_active_power'
    tokens=(row.split(b';',3)[2].strip() for row in f)
    x=np.fromiter((-1 if t in (b'?',b'') else round(float(t)*1000) for t in tokens),dtype=np.int32)
assert (len(x),int((x==-1).sum()),int((x>=8000).sum()))==(2075259,25979,367)
if Path('potencia.npy').exists():
    assert np.array_equal(x,np.load('potencia.npy'))
else:
    np.save('potencia.npy',x)
print('Serie verificada',len(x))
