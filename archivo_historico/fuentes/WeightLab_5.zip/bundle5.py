from pathlib import Path
import hashlib,zipfile,shutil
files=set()
for glob in '*.py *.cc *.cpp *.md *.csv *.plan *.json *.bin *.npy *.sha256 *.log LICENSE-Pythia NOTICE.txt Busquedas.txt requirements.txt env setup.sh eval.sh'.split():
 files.update(Path('.').glob(glob))
files=sorted(p for p in files if p.name not in ['teacher.npy','ext.npy','discarded.npy','discarded.log','repair.log','rest.log','eval.log','ext.log','follow.log','shards.log','shards.py'] and not p.name.startswith('piece'))
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
Path('SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.name}\n' for p in files))
out='/mnt/data/WeightLab_5.zip'
with zipfile.ZipFile(out,'w') as z:
 for p in files+[Path('SHA256SUMS')]:z.write(p,p.name,compress_type=zipfile.ZIP_STORED if p.suffix=='.bin' else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 print(len(z.namelist()),Path(out).stat().st_size)
shutil.copyfile('WeightLab_5.md','/mnt/data/WeightLab_5.md')
