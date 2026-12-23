from pathlib import Path
import zipfile,hashlib
files='README18.md LICENSE-QWEN experiment.py score18.py report18.py download18.py second.py source16.py extra.py run18.sh model.py fast.py body16.py rates16.py gemm.cpp kernel.cpp config.json b1 b2 b3 b4 test7.npy cal7.npy reference15.npz scores18.npz results18.txt body18.log download18.log extra.log head18.log basis18.npy archive18.py'.split()
files+=[f'aux{i}.npz' for i in range(28)]
files+='rescue18.py reportfix.py rescued.npz fix.log fixed.txt'.split()+[f'fix{i}.npz' for i in range(2,8)]
out='/mnt/data/WeightLab_18.zip'
Path('/mnt/data').mkdir(exist_ok=True,parents=True)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for k in files:z.write(k)
 z.writestr('SHA256SUMS',''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in files))
with zipfile.ZipFile(out) as z:assert not z.testzip()
print(len(files),Path(out).stat().st_size)
