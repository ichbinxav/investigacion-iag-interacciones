from pathlib import Path
import numpy as np,zipfile,hashlib
c=np.stack([np.load('layer%d.npz'%i)['c'] for i in range(28)])
np.savez('corrections.npz',shared=c[::2,0],iter=c[:,1:3],sparse=c[:,3:5])
files=['kernel.cpp','run.sh','LICENSE-QWEN','g1','g2','lab.log','download.log','score.log','audit.log','LEEME.md','drift.csv','scores.npz','corrections.npz','isolate.npz','isolate.log','cal7.npy','test7.npy','summary.txt']
files+=sorted(p.name for p in Path('.').glob('*.py'))+sorted(p.name for p in Path('.').glob('*.json'))
out='/mnt/data/WeightLab_12.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name in files:z.write(name)
 z.writestr('SHA256SUMS',''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in files))
with zipfile.ZipFile(out) as z:assert not z.testzip()
print(len(files),Path(out).stat().st_size)
