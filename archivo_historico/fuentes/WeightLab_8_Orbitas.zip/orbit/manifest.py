"""Bundle the private research record. Does not publish or include raw corpus dumps."""
import sys,hashlib,zipfile
from pathlib import Path
src=Path('.');dest=Path(sys.argv[1])
chosen=[]
for p in src.rglob('*'):
 if not p.is_file() or p.is_symlink() or any(x.startswith('.') for x in p.parts):continue
 if len(p.parts)>1 and p.parts[0]!='larger':continue
 if p.name.startswith('tmp_') or p.name=='SHA256SUMS':continue
 if p.name in ['env','NOTICE','LICENSE-Pythia','LICENSE-QWEN','head1','head7'] or p.suffix in ('.md','.py','.sh','.cc','.cpp','.csv','.npy','.json','.log','.txt','.sha256','.patch'):chosen.append(p)
chosen=sorted(chosen)
Path('SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n' for p in chosen))
chosen.append(Path('SHA256SUMS'))
with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for p in chosen:z.write(p,'orbit/'+str(p))
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 for k in ('orbit/model.py','orbit/NOTICE','orbit/engine.py','orbit/Fronteras.md','orbit/alltests.csv','orbit/larger/first_plain4.json','orbit/WeightLab_8_Orbitas.md','orbit/three.json'):assert k in z.namelist(),k
print(dest,len(chosen),dest.stat().st_size)
