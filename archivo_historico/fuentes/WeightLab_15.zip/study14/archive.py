from pathlib import Path
import zipfile,hashlib
out='/mnt/data/WeightLab_14.zip'
with zipfile.ZipFile('/mnt/data/WeightLab_13.zip') as s,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for k in s.namelist():
  if k!='SHA256SUMS':z.writestr(k,s.read(k))
 for p in Path('study14').iterdir():
  if p.is_file() and not p.stem[1:].isdigit():z.write(p)
with zipfile.ZipFile(out) as z:
 assert not z.testzip()
 assert 'study14/local48.npz' in z.namelist()
print(Path(out).stat().st_size)
