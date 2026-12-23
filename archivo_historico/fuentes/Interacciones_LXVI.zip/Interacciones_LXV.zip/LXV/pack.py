import hashlib,zipfile
from pathlib import Path
out=Path('../Interacciones_LXV.zip')
files=sorted(p for p in Path('.').rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='MANIFEST.sha256')
Path('MANIFEST.sha256').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p}\n' for p in files))
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for p in files+[Path('MANIFEST.sha256')]:z.write(p,'LXV/'+str(p))
with zipfile.ZipFile(out) as z:assert z.testzip() is None;print(len(z.namelist()),out.stat().st_size)
