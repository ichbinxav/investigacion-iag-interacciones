from pathlib import Path
import zipfile,hashlib
out='/mnt/data/WeightLab_13.zip'
with zipfile.ZipFile('/mnt/data/WeightLab_12.zip') as src,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for k in src.namelist():
  if k!='SHA256SUMS':z.writestr(k,src.read(k))
 for p in Path('study13').iterdir():
  if p.is_file():z.write(p)
with zipfile.ZipFile(out) as z:assert not z.testzip()
