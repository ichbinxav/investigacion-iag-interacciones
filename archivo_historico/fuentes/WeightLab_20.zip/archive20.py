from pathlib import Path
import zipfile,hashlib
files='README20.md LICENSE-QWEN experiment.py download18.py second.py source16.py extra.py run20.sh model.py fast.py body16.py rates16.py gemm.cpp kernel.cpp config.json b1 b2 b3 b4 test7.npy cal7.npy train.npy reference15.npz scores19.npz download18.log extra.log archive20.py code19.py tc19.cpp emb19.py emb19.log awloss.npz code20.py tc20.cpp body20.py head20.py cal20.py cal20.log body20.log head20.log pack20.py pack20.log report20.py audit20.py audit20.txt sweep20.txt teacher20.npy gains20.npy heads20.npz scores20.npz results20.txt'.split()
files+=['fair20.py','fair20.log','fair20.npz','verdict20.py','verdict20.txt']
files+=[f'{k}_{i}.npz' for k in ['learn19','stat20','rows20'] for i in range(28)]
out='/mnt/data/WeightLab_20.zip'
Path('/mnt/data').mkdir(exist_ok=True,parents=True)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for k in files:z.write(k)
 z.writestr('SHA256SUMS',''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in files))
with zipfile.ZipFile(out) as z:assert not z.testzip()
print(len(files),Path(out).stat().st_size)
