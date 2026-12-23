from pathlib import Path
import zipfile
out='/mnt/data/WeightLab_15.zip'
with zipfile.ZipFile('/mnt/data/WeightLab_14.zip') as s,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for k in s.namelist():z.writestr(k,s.read(k))
 for p in Path('study15').iterdir():
  if p.is_file() and not p.stem[1:].isdigit() and p.name!='oldlogits.npy':z.write(p)
with zipfile.ZipFile(out) as z:
 assert not z.testzip()
 assert 'study15/scores15.npz' in z.namelist()
print(Path(out).stat().st_size)
