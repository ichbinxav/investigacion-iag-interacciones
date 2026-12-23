from pathlib import Path
import zipfile,hashlib
include=['LEEME16.md','run.sh','LICENSE-QWEN','config.json','b1','b2','b3','b4','kernel.cpp','cal7.npy','test7.npy','body.log','download.log','score16.log','isolate16.log','isolated16.json','scores16.npz','reference15.npz','checks.txt','summary.txt','norm.npy','gate.npy','bits.json','results16.json']
include+=sorted(p.name for p in Path('.').glob('*.py'))+[k+'.npz' for k in ['early48','early216','late216','unbounded','gated']]
out='/mnt/data/WeightLab_16.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for k in include:z.write(k)
 z.writestr('SHA256SUMS',''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in include))
with zipfile.ZipFile(out) as z:assert not z.testzip()
print(len(include),Path(out).stat().st_size)
